from gql import gql as GQLQuery


class GQLQueries:

    getAssetByPath = GQLQuery("""
fragment repoMetadata on Asset {
  repo_assetId
  repo_name
  repo_path
  repo_createDate
  repo_createdBy {
    id
    __typename
  }
  repo_modifyDate
  repo_modifiedBy
  primary_etag
  repo_state
  repo_representations {
    composite
    directory
    file
    __typename
  }
  dc_format
  storage_deviceCreateDate
  storage_deviceModifyDate
  storage_region
  storage_assignee {
    id
    type
    __typename
  }
  repository {
    repo_repositoryId
    repo_repositoryType
    repo_owner {
      id
      __typename
    }
    __typename
  }
  repo_ancestors
  repo_ancestorInfo {
    assetId
    assetSubType
    assetType
    __typename
  }
  repo_assetClass
  repo_assetType
  repo_assetSubType
  repo_pinnedVersion
  repo_pinnedVersionModifyDate
  repo_capabilities {
    file {
      name
      type
      state
      error
      __typename
    }
    composite {
      name
      type
      state
      error
      __typename
    }
    directory {
      name
      type
      state
      error
      __typename
    }
    __typename
  }
  primaryLink {
    href
    templated
    __typename
  }
  blockUploadLink {
    href
    templated
    __typename
  }
  ... on Composite {
    repo_version
    repo_size
    isComposite
    storage_assetIdToken
    primaryLink {
      href
      __typename
    }
    blockDownloadLink {
      href
      __typename
    }
    renditionLink {
      href
      __typename
    }
    componentLink {
      href
      __typename
    }
    __typename
  }
  ... on File {
    repo_version
    repo_size
    isFile
    storage_assetIdToken
    primaryLink {
      href
      __typename
    }
    blockDownloadLink {
      href
      __typename
    }
    renditionLink {
      href
      __typename
    }
    tiff_imageLength
    tiff_imageWidth
    __typename
  }
  __typename
}

fragment applicationMetadata on Asset {
  appMetadata {
    am: valueOf(key: "")
    __typename
  }
  __typename
}

query getAssetByPath($assetPath: String!) {
  resolveUserHome {
    ...repoMetadata
    ... on Directory {
      assetByRelativePath(relativePath: $assetPath) {
        ...repoMetadata
        ... on Directory {
          repo_assetId
          list1: childrenConnection(
            first: 100
            orderBy: [{field: MODIFY_DATE, direction: DESCENDING}]
            filter: {dc_format: null}
          ) {
            edges {
              node {
                ...repoMetadata
                ...applicationMetadata
                __typename
              }
              __typename
            }
            pageInfo {
              endCursor
              hasNextPage
              __typename
            }
            __typename
          }
          __typename
        }
        __typename
      }
      __typename
    }
    __typename
  }
}
    """.strip())

    getChildren = GQLQuery("""
fragment repoMetadata on Asset {
  repo_assetId
  repo_name
  repo_path
  repo_createDate
  repo_createdBy {
    id
    __typename
  }
  repo_modifyDate
  repo_modifiedBy
  primary_etag
  repo_state
  repo_representations {
    composite
    directory
    file
    __typename
  }
  dc_format
  storage_deviceCreateDate
  storage_deviceModifyDate
  storage_region
  storage_assignee {
    id
    type
    __typename
  }
  repository {
    repo_repositoryId
    repo_repositoryType
    repo_owner {
      id
      __typename
    }
    __typename
  }
  repo_ancestors
  repo_ancestorInfo {
    assetId
    assetSubType
    assetType
    __typename
  }
  repo_assetClass
  repo_assetType
  repo_assetSubType
  repo_pinnedVersion
  repo_pinnedVersionModifyDate
  repo_capabilities {
    file {
      name
      type
      state
      error
      __typename
    }
    composite {
      name
      type
      state
      error
      __typename
    }
    directory {
      name
      type
      state
      error
      __typename
    }
    __typename
  }
  primaryLink {
    href
    templated
    __typename
  }
  blockUploadLink {
    href
    templated
    __typename
  }
  ... on Composite {
    repo_version
    repo_size
    isComposite
    storage_assetIdToken
    primaryLink {
      href
      __typename
    }
    blockDownloadLink {
      href
      __typename
    }
    renditionLink {
      href
      __typename
    }
    componentLink {
      href
      __typename
    }
    __typename
  }
  ... on File {
    repo_version
    repo_size
    isFile
    storage_assetIdToken
    primaryLink {
      href
      __typename
    }
    blockDownloadLink {
      href
      __typename
    }
    renditionLink {
      href
      __typename
    }
    tiff_imageLength
    tiff_imageWidth
    __typename
  }
  __typename
}

fragment applicationMetadata on Asset {
  appMetadata {
    am: valueOf(key: "")
    __typename
  }
  __typename
}

fragment effectivePermissions on Asset {
  effectivePermissions {
    aclPolicy
    annotations
    applicationMetadata
    default
    directory
    primary
    __typename
  }
  __typename
}

query getChildren($assetId: ID!, $storageRegion: String, $first: Int!, $after: String, $orderBy: [OrderByInput!], $filter: AssetFilter) {
  resolveAssetById(assetId: $assetId, storageRegion: $storageRegion) {
    ... on Directory {
      repo_assetId
      repo_ancestors
      childrenConnection(
        first: $first
        after: $after
        orderBy: $orderBy
        filter: $filter
      ) {
        edges {
          node {
            ...repoMetadata
            ...applicationMetadata
            ...effectivePermissions
            __typename
          }
          __typename
        }
        pageInfo {
          endCursor
          hasNextPage
          __typename
        }
        __typename
      }
      __typename
    }
    __typename
  }
}
    """.strip())
