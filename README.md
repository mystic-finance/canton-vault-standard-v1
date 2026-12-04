# Canton vault

A vault implementation for Canton, built on the Splice token standard
(CIP-56 / CIP-112).

A vault accepts deposits of a single underlying instrument and issues share
holdings against them, which can later be redeemed for the underlying. Shares
are ordinary token standard holdings, so anything that supports the token standard will support
vault shares.

Design: [Design: Canton Vault standard](https://docs.google.com/document/d/1xQG-5p7m9Rh59QYs8UwL_LyaEWbQDCQBuSajRHXBRFw/edit).

Deposit and redemption work end to end, although the interfaces will change.

## How it works

`Vault_Deposit` moves the underlying to the vault's custodian through the transfer factory and mints share holdings to the receiver in one
transaction. A leg that comes back pending rather than completed mints nothing.
The reverse applies to redemptions - the caller names the holdings that fund each leg in
`extraArgs.context`, since a registry cannot search the ledger to find them.

Pricing is fixed for a rate period published on the vault's view, with optionally
linear or continuous accrual. Each vault takes its price from one of two sources, set
at creation: its either a pool, measured from the custodian's holdings at each
roll, or an oracle, used up via roll by attestations of the price per share. Attestations are of each vault's oracle feed, and how fresh it must be is the operator's choice. Every
quantity rounds in the vault's favour, and a deposit that would mint zero
shares is rejected. Without accrual, no action reads the clock and the period's end
and any expiry are checked as ledger-time bounds - this happens because the token standard checks period deadlines, so an action prepared for external signing stays valid until its period ends.

The choices are nonconsuming, so concurrent deposits do not contend on the vault
contract. Each action records what it moved, and the registrar folds those in
when it opens the next rate period, merging them as they accumulate so a roll
stays small. Each action is also reported to the parties who took it and its
receiver, through a log created and archived in the same transaction, as the
token standard's event log does: it shows in their transaction history and
leaves nothing on the ledger.

## Queued requests

A queued vault takes a request instead of settling at once. The request names
its terms, and the vault publishes the allocations it needs as the token
standard's `AllocationRequest`: the requester's escrow and the receiver's
authorization, each specified exactly, committed until the request's period ends
plus the vault's window, and under the request's own settlement, so an allocation
made for one request can settle no other. Wallets allocate as requested; the
executors bind the allocations to the request before its period ends, so nobody
funds a request after seeing its price, and a request left unfunded is dropped.
The bound request is registrar-signed, and its id is the rate period it was made
in.

Once that period closes, executors fulfil requests in batches, settling both
registries' legs in one transaction, at the price struck when the next period has been
opened: everyone who requested in a period gets one price, which nobody knew
when they requested. A request filled later than that gets the current price if
it is worse for the requester, so a late fill never beats the market. A
requester may set a minimum below which the request is not filled.

A vault priced by its oracle may hold assets outside its pool, so it may not be
able to pay every redemption at once. Its roll allots each earlier period a share
of that period's unfilled requests, the oldest first, and every request of the
period fills that share. A redemption escrow pays the registrar's
`redemptionAccount`, which burns what is filled and holds the rest until a later
period fills it, at that period's price since the wait is the vault's, or the
owner reclaims it. For the same reason a request's first fill is measured from
the first period that allotted its period a share, not the one right after it. Executors can settle the escrow only
into that account, so they cannot move a holder's shares anywhere else. Instant
redemptions are paid while the pool lasts.

A batch settles whole or not at all, so one request that cannot settle, such as
a receiver its registry has blocked, fails the rest. Executors dry-run a batch,
settle the requests that pass, and `Reject` the one that fails, which returns
its escrow and reports why. Each request settles as its own batch on each
registry, all inside one fulfilment transaction.

Fulfilments and rejections are reported to the requester and receiver through a
log created and archived in the same transaction, as the token standard's event
log does, so they leave nothing on the ledger. Requests expire with their escrow.
The registrar folds period flows together as they accumulate
(`PeriodFlow_Merge`) and drops expired requests and old struck prices, so neither
the roll nor the ledger grows with activity.

## Trust and limitations

- The registrar is trusted. It strikes the price at each roll from the pool it
  measures, or the attestation it is given, allots what an oracle-priced vault
  can pay, holds the shares of partly filled redemptions, pauses the vault and re-pins its factories, and as admin of the
  share instrument it can issue itself shares and drain the pool. Holders rely
  on it as they rely on a fund's administrator.
- A roll may move the price only within the vault's limits: a rise of so many
  basis points a year, pro rata for the period, and a one-off fall. A move
  beyond them, or a change to them, needs the custodian as well as the
  registrar, so a wrong measurement or attestation cannot reprice the vault
  on one party's word. The oracle cannot be the registrar.
- Each vault has its own custodian. Every unlocked holding of the underlying the
  custodian owns counts as the vault's pool, so two vaults sharing one would
  count each other's assets. The ledger cannot check this; the registrar must
  not reuse a custodian.
- Prices are fixed for a rate period. Value that enters or leaves the pool
  outside vault actions, such as yield or a loss, shows only at the next roll:
  roll promptly after one, and use accrual for steady yield. On Canton Coin a
  period is at most 90 days, the longest a transfer may live.
- Each redemption specifies the pool holdings it will draw from. If two redemptions target the same holding, they conflict, and one will fail.
  To avoid this, clients randomly select holdings and retry failed transactions. Keeping the pool distributed across multiple holdings allows redemptions to execute in
  parallel. Periodically consolidating those holdings keeps the number of inputs required for a roll manageable, since a Canton Coin transfer supports a maximum of 100 inputs.

## Packages

| | |
| --- | --- |
| `api/canton-vault-v1/` | `canton-vault-v1` — the `Vault` interface and its types, which every vault implements |
| `api/canton-vault-async-deposit-v1/` | `canton-vault-async-deposit-v1` — `VaultAsyncDeposit`, for vaults that queue deposits |
| `api/canton-vault-async-redeem-v1/` | `canton-vault-async-redeem-v1` — `VaultAsyncRedeem`, for vaults that queue redemptions |
| `reference/` | `canton-vault-reference-v1` — the instant vault, and queued-deposit and queued-redemption vaults |
| `test/` | `canton-vault-standard-test` — Daml Script tests and a mock underlying registry |
| `dependencies/` | [Splice release and package inventory](dependencies/VERSIONS.md) |

## Build

Requires JDK 17, SDK 3.5.2, and a standalone [dpm](https://github.com/digital-asset/dpm/releases/tag/1.1.3) with Gitlinks support. CI uses dpm 1.1.3. Put the standalone executable on your PATH ahead of `~/.dpm/bin`. Installing SDK 3.5.2 writes its bundled dpm 1.0.21 there.

```sh
export DPM_SDK_VERSION=3.5.2
dpm install "$DPM_SDK_VERSION"
dpm install package
dpm build --all
cd test && dpm test
```

## License

Apache 2.0 — see [LICENSE](LICENSE).
