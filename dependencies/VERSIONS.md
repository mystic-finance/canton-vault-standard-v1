# Splice DARs

The vault packages use Gitlinks to fetch the released DARs from [Splice 0.8.4](https://github.com/canton-network/splice/tree/fa6b029f2563423f3f612302cfdc84986366479d/daml/dars). The manifests pin the release commit so the packages have the same IDs as the original vendored DARs. The release inventory also includes allocation-request-v1, which no vault package imports directly.

When updating Splice, compare the upstream DARs with the release bundle, update the commit and filenames in the consuming manifests, then run the build and tests in the [README](../README.md#build).

The Splice DARs are licensed under Apache 2.0, copyright Digital Asset (Switzerland) GmbH and its affiliates.

| DAR |
| --- |
| [splice-api-token-metadata-v1-1.0.0.dar](https://github.com/canton-network/splice/blob/fa6b029f2563423f3f612302cfdc84986366479d/daml/dars/splice-api-token-metadata-v1-1.0.0.dar) |
| [splice-api-token-holding-v1-1.0.0.dar](https://github.com/canton-network/splice/blob/fa6b029f2563423f3f612302cfdc84986366479d/daml/dars/splice-api-token-holding-v1-1.0.0.dar) |
| [splice-api-token-holding-v2-1.0.0.dar](https://github.com/canton-network/splice/blob/fa6b029f2563423f3f612302cfdc84986366479d/daml/dars/splice-api-token-holding-v2-1.0.0.dar) |
| [splice-api-token-transfer-events-v2-1.0.0.dar](https://github.com/canton-network/splice/blob/fa6b029f2563423f3f612302cfdc84986366479d/daml/dars/splice-api-token-transfer-events-v2-1.0.0.dar) |
| [splice-api-token-transfer-instruction-v1-1.0.0.dar](https://github.com/canton-network/splice/blob/fa6b029f2563423f3f612302cfdc84986366479d/daml/dars/splice-api-token-transfer-instruction-v1-1.0.0.dar) |
| [splice-api-token-transfer-instruction-v2-1.0.0.dar](https://github.com/canton-network/splice/blob/fa6b029f2563423f3f612302cfdc84986366479d/daml/dars/splice-api-token-transfer-instruction-v2-1.0.0.dar) |
| [splice-api-token-allocation-v1-1.0.0.dar](https://github.com/canton-network/splice/blob/fa6b029f2563423f3f612302cfdc84986366479d/daml/dars/splice-api-token-allocation-v1-1.0.0.dar) |
| [splice-api-token-allocation-v2-1.0.0.dar](https://github.com/canton-network/splice/blob/fa6b029f2563423f3f612302cfdc84986366479d/daml/dars/splice-api-token-allocation-v2-1.0.0.dar) |
| [splice-api-token-allocation-instruction-v1-1.0.0.dar](https://github.com/canton-network/splice/blob/fa6b029f2563423f3f612302cfdc84986366479d/daml/dars/splice-api-token-allocation-instruction-v1-1.0.0.dar) |
| [splice-api-token-allocation-instruction-v2-1.0.0.dar](https://github.com/canton-network/splice/blob/fa6b029f2563423f3f612302cfdc84986366479d/daml/dars/splice-api-token-allocation-instruction-v2-1.0.0.dar) |
| [splice-api-token-allocation-request-v1-1.0.0.dar](https://github.com/canton-network/splice/blob/fa6b029f2563423f3f612302cfdc84986366479d/daml/dars/splice-api-token-allocation-request-v1-1.0.0.dar) |
| [splice-api-token-allocation-request-v2-1.0.0.dar](https://github.com/canton-network/splice/blob/fa6b029f2563423f3f612302cfdc84986366479d/daml/dars/splice-api-token-allocation-request-v2-1.0.0.dar) |
| [splice-token-standard-utils-2.0.0.dar](https://github.com/canton-network/splice/blob/fa6b029f2563423f3f612302cfdc84986366479d/daml/dars/splice-token-standard-utils-2.0.0.dar) |
| [splice-test-token-v2-1.0.1.dar](https://github.com/canton-network/splice/blob/fa6b029f2563423f3f612302cfdc84986366479d/daml/dars/splice-test-token-v2-1.0.1.dar) |
