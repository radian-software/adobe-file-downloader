#!/usr/bin/env python3

import dotenv

dotenv.load_dotenv()

import argparse
import hashlib
import json
import os
from pathlib import Path
import requests
import shutil
import sys
from typing import cast

import browser_cookie3
from gql import Client as GQLClient, gql as GQLQuery
from gql.transport.requests import RequestsHTTPTransport as GQLRequestsHTTPTransport
from requests.cookies import RequestsCookieJar

from monkeypatch import monkeypatch_browser_cookie3
from queries import GQLQueries

parser = argparse.ArgumentParser()
parser.add_argument(
    "dest_dir",
    type=Path,
    help="Directory to copy downloaded contents into",
)
parser.add_argument(
    "--src-prefix",
    type=Path,
    default=Path("/"),
    help="Only download files within this Adobe directory prefix",
)
parser.add_argument(
    "--delete",
    action="store_true",
    help="Also delete files (within src-prefix) no longer present in Adobe. TODO implement this",
)
args = parser.parse_args()

monkeypatch_browser_cookie3()

src_prefix = cast(Path, args.src_prefix)
dest_dir = cast(Path, args.dest_dir).resolve()
should_delete = cast(bool, args.delete)

if {".", ".."} & set(src_prefix.parts):
    raise RuntimeError("Illegal component in --src-prefix")

if src_prefix.is_absolute():
    src_prefix = src_prefix.relative_to("/")


def get_api_token() -> str:
    cookies = browser_cookie3.firefox()
    resp = requests.post(
        "https://adobeid-na1.services.adobe.com/ims/check/v6/token",
        data={
            "client_id": "CCHomeWeb1",
            "scope": "AdobeID,openid,gnav,read_organizations,creative_sdk,additional_info.optionalAgreements,additional_info.screen_name,additional_info.roles,additional_info.projectedProductContext,additional_info.ownerOrg,tk_platform,piip_read,tk_platform_sync,af_byof,firefly_api,pps.read,ab.manage,uds_read,indesign_services,account_cluster.read,accounts.read,profile",
        },
        cookies=cookies,
        headers={
            "origin": "https://www.adobe.com",
            "referer": "https://www.adobe.com/",
        },
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


api_token = get_api_token()
headers = {
    "authorization": f"Bearer {api_token}",
    "x-api-key": "CCHomeWeb1",
}
gql_client = GQLClient(
    transport=GQLRequestsHTTPTransport(
        url="https://platform-cs-edge.adobe.io/graphql",
        headers=headers,
    )
)


ADOBE_CACHE = ".adobe-cache.json"
try:
    with open(dest_dir / ADOBE_CACHE) as f:
        cache = json.load(f)
    if cache["version"] != 2:
        raise FileNotFoundError
except FileNotFoundError:
    cache = {
        "version": 2,
        "etags": {},
        "hashes": {},
    }


def sync_directory(relpath: Path):
    displaypath = f"/{relpath}/" if relpath != Path(".") else "/"
    if not (dest_dir / relpath).is_dir() or (dest_dir / relpath).is_symlink():
        try:
            shutil.rmtree(dest_dir / relpath)
            print(f"{displaypath} REMOVE CONFLICTING")
        except FileNotFoundError:
            pass
    (dest_dir / relpath).mkdir(parents=True, exist_ok=True)
    print(f"{displaypath} LIST DIRECTORY")
    initial_resp = gql_client.execute(
        GQLQueries.getAssetByPath,
        variable_values={
            "assetPath": str(Path("/") / relpath),
        },
    )["resolveUserHome"]["assetByRelativePath"]
    children = initial_resp["list1"]
    has_next_page = children["pageInfo"]["hasNextPage"]
    pagination_cursor = {}
    page_num = 1
    while True:
        if has_next_page:
            print(f"{displaypath} LIST DIRECTORY (PAGE {page_num})")
            children = gql_client.execute(
                GQLQueries.getChildren,
                variable_values={
                    "assetId": initial_resp["repo_assetId"],
                    "first": 100,
                    "filter": {
                        "dc_format": None,
                    },
                    "orderBy": {
                        "direction": "DESCENDING",
                        "field": "MODIFY_DATE",
                    },
                    "storageRegion": initial_resp["storage_region"],
                    **pagination_cursor,
                },
            )["resolveAssetById"]["childrenConnection"]
            has_next_page = children["pageInfo"]["hasNextPage"]
            pagination_cursor = {"after": children["pageInfo"]["endCursor"]}
            page_num += 1
        for child in children["edges"]:
            subpath = relpath / child["node"]["repo_name"]
            match child["node"]["repo_assetClass"]:
                case "DIRECTORY":
                    sync_directory(subpath)
                case "FILE":
                    asset_id = child["node"]["repo_assetId"]
                    cur_etag = child["node"]["primary_etag"]
                    last_etag = cache["etags"].get(asset_id)
                    if (
                        not (dest_dir / subpath).is_file()
                        or (dest_dir / subpath).is_symlink()
                    ):
                        try:
                            shutil.rmtree(dest_dir / subpath)
                            print(f"/{subpath} REMOVE CONFLICTING")
                        except FileNotFoundError:
                            pass
                    if cur_etag == last_etag:
                        cur_hash = hashlib.sha1(usedforsecurity=False)
                        try:
                            with open(dest_dir / subpath, "rb") as f:
                                while chunk := f.read(1024**2):
                                    cur_hash.update(chunk)
                        except FileNotFoundError:
                            pass
                        if cur_hash.hexdigest() == cache["hashes"].get(asset_id):
                            print(f"/{subpath} UNCHANGED FILE")
                            continue
                        # No match? User changed the file locally
                        # since last download, revert it
                    if (dest_dir / subpath).is_file():
                        print(f"/{subpath} CHANGED FILE")
                    else:
                        print(f"/{subpath} NEW FILE")
                    new_hash = hashlib.sha1(usedforsecurity=False)
                    with open(dest_dir / subpath, "wb") as f:
                        with requests.get(
                            child["node"]["primaryLink"]["href"],
                            headers=headers,
                            stream=True,
                        ) as conn:
                            for chunk in conn.iter_content(chunk_size=1024**2):
                                f.write(chunk)
                                new_hash.update(chunk)
                    cache["etags"][asset_id] = cur_etag
                    cache["hashes"][asset_id] = new_hash.hexdigest()
                case asset_class:
                    raise RuntimeError(f"Unexpected asset class {asset_class}")
        if not has_next_page:
            break


try:
    sync_directory(src_prefix)
finally:
    with open(dest_dir / (ADOBE_CACHE + ".tmp"), "w") as f:
        json.dump(cache, f, indent=2)
        f.write("\n")
    (dest_dir / (ADOBE_CACHE + ".tmp")).rename(dest_dir / ADOBE_CACHE)
