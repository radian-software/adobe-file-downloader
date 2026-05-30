#!/usr/bin/env python3

from typing import cast

import browser_cookie3
from gql import Client as GQLClient, gql as GQLQuery
from gql.transport.requests import RequestsHTTPTransport as GQLRequestsHTTPTransport
from requests.cookies import RequestsCookieJar

from monkeypatch import monkeypatch_browser_cookie3
from queries import GQLQueries

monkeypatch_browser_cookie3()

cookies = browser_cookie3.firefox()

gql_client = GQLClient(
    transport=GQLRequestsHTTPTransport(
        url="https://platform-cs-edge.adobe.io/graphql",
        # https://github.com/graphql-python/gql/issues/593
        cookies=cast(RequestsCookieJar, cookies),
    )
)

resp = gql_client.execute(GQLQueries.getChildren)
