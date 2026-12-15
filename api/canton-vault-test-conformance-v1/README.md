# canton-vault-test-conformance-v1

Daml Script properties that check a vault against the Canton vault standard
(`canton-api-vault-v1`, `canton-api-vault-async-deposit-v1`,
`canton-api-vault-async-redeem-v1`, `canton-api-vault-event-log-v1`). Write one adapter
for your vault, run one script, and every rule the suite can check through the
interfaces is exercised against it.

The suite depends only on the standard's packages, the Splice token-standard
APIs and `daml-script`. It knows nothing about any particular implementation.

## What it checks

| Property | Rule |
| :- | :- |
| `previewsMatchActions` | Each preview is what its action then does. |
| `conversionsBoundPreviews` | Previews never beat the fee-free conversions. |
| `roundTripsDoNotProfit` | Depositing and redeeming, or minting and withdrawing, returns no more than went in. |
| `maxLimitsHold` | Each max method's amount goes through. A vault may understate its limits, so one unit more isn't checked. |
| `lockedSharesAreNotRedeemed` | Shares under a lock that hasn't expired count as none in `maxRedeem` and `maxWithdraw`, and no instant exit burns them; a lock without an `expiresAt` counts as unexpired. |
| `viewQuotesEveryPath` | A wallet quoting from the vault's view and its price's alone, by the formulas `Vault` states, gets every read method's answer, midway through a period and with an accruing rate. |
| `slippageLimitsRefuseAndMoveNothing` | An action just past its limit fails with `vaultSlippageExceeded` and moves nothing. |
| `actorsBeyondTheAccountAreRefused` | The actors must be exactly the sender's or owner's parties. |
| `anAccountWithNoOwnerIsRefused` | An account with no owner is refused everywhere, and `maxDeposit`/`maxMint` are zero for it. |
| `aBasicAccountIsAccepted` | A party's basic account deposits and redeems, instantly or through a request as the vault offers each direction, and the instant paths' max methods leave room for it. |
| `actionsLeaveTheVaultInPlace` | No deposit, mint, withdrawal, redemption or request archives the vault contract. |
| `thePoolSitsInTheCustodianAccount` | The view's `custodian` account has an owner; a deposit, instant or queued, lands in it, and an instant redemption pays from it. |
| `actionsMoveTheAccountsNamed` | Shares and payouts go to the accounts named. |
| `nothingIsIssuedForNothing` | A deposit or mint that would issue no shares fails. |
| `actionsFailWhenThePeriodEnds` | Every action fails at the price's `validUntil`. |
| `publicReadsServeTheView` | `Vault_PublicFetch` and `VaultPrice_PublicFetch` return the views; `Vault_PublicConvertToAssets` agrees with `convertToAssets`. |
| `pricesDoNotOverlap` | Opening the next period publishes a new price, which starts no later than it was published, and the last one is archived or ends before it starts. |
| `instantActionsAreReported` | Each instant action is reported once, with what moved, the price it was made at and the fee it took, to both accounts' parties and the actors. |
| `queuedDirectionsHaveNoInstantPath` | A queued direction's previews fail, its maxes are zero and its instant actions fail. |
| `requestsPublishTheirTerms` | A request publishes allocation requests under the vault's executors, committed until its `requestedBefore` plus the window; the async view says when requests are priced, when their fee is fixed and how they share a shortfall. |
| `requestTimesAreChecked` | A request is refused if its `requestedAt` is after the ledger time, if it is made at or after its `requestedBefore`, or if its deadline is past the window or not after its `requestedBefore`; an earlier deadline it chooses is the one its allocations carry. |
| `requestsBelowTheMinimumAreRefused` | A vault deployed with a minimum request states it under `canton-vault/min-request`, refuses a request one unit below it and accepts one of exactly that size. |
| `requestsAreFundedBeforeTheirRequestedBefore` | A request's funding is refused at its `requestedBefore`, and accepted before it. |
| `requestsAreEndedByTheirParties` | The requester and the receiver can decline and the executors can withdraw, each reported with its close reason. |
| `requestsAreFilled` | A funded request is pending until filled, and the receiver is paid. |
| `minimumsAreHonoured` | A request whose minimum no fill can meet stays queued and pays nothing. |
| `fillsNameTheirPriceAndBatch` | Each fill names a batch no fill in another transaction shares, and the price and fee its shares follow from. |
| `requestIdsKeepTheirPromise` | A direction's requests take the id `0` all or none, and two sharing another id are filled together, at one rate. |
| `shortfallsFollowTheFillOrder` | A vault declaring `oldest-first` or `pro-rata`, run short by half of two equal requests of different ids, fills the older whole and the newer not at all, or each by half. |
| `partlyFilledRestsAreReclaimed` | A request filled in part through `shortfall` has its rest returned by the direction's reclaim choice at its deadline, and not before; the request is then gone. |
| `pendingRebuildsFromEvents` | What a request has queued, rebuilt from the events alone, equals the pending methods at every step. |
| `delegatesActWithinTheirAllowance` | `VaultDelegateAuth` works against the vault, and its allowance is spent. |

Properties that don't apply are skipped, with a `debug` line saying why: the
queued ones on a vault that queues nothing, a fee configuration the vault
doesn't offer, and so on.

## Running it against your vault

Implement a `Harness` (in `Canton.Vault.Testing.V1.Harness`). It is the part
of driving a vault that the standard leaves to you:

- `deploy` creates a fresh vault for a `VaultConfig` (fees, an optional
  deposit cap, an optional accrual and an optional minimum request), or
  returns `None` if you don't offer that configuration.
- The `Deployment` it returns says who can read the vault on-ledger, finds the
  vault and its current price as they stand, funds a party with the underlying,
  and serves the choice context and disclosures your endpoint would serve for
  an entry or an exit, the vault and its price among them. An exit's context
  names all the account's shares, locked ones included. It also ends the
  price's period, no earlier than its `validUntil`, and opens the next, and, if
  you can, changes the vault's value from outside, as yield or a loss would.
- For a vault with a queued direction, `queue` makes allocations as a wallet
  would, accepts a request's funding or returns the vault's refusal, fills, rejects, and names a party's
  requests for the pending methods. If you can, its `shortfall` opens a
  period able to pay only part of what is queued and fills as your fill order
  says, and its `reclaim` serves the context for taking back the rest of a
  request filled in part. Each returns the transaction trees it submitted, so the suite can read
  your events.
- `issue` is for test environments where a deposit can't complete through the
  vault, for example a registry that needs the custodian's consent. It gives a
  party shares that your books count, and the properties that need a deposit to
  succeed are then skipped.
- If your share registry can, `lockShares` locks a party's shares with the
  `expiresAt` and `expiresAfter` given, as a lender or a vesting schedule would.

Then, in a test package that depends on this one:

```daml
import Canton.Vault.Testing.V1.Suite (conformance)

myVaultConforms : Script ()
myVaultConforms = conformance myHarness
```

`conformance` runs every property and stops at the first failure. To see each
property as its own test, call them one by one from `Canton.Vault.Testing.V1.Suite.properties`.
A run too large for one script, which the script service cancels with
`StatusCancelled`, can be split with `conformanceOf` over parts of `properties`.

Two adapters show the shape: `test`'s `ConformanceReference` runs the
suite against the three reference vaults, and `canton-vault-test-minimal-vault-v1`
is a small independent vault with its adapter.

## Not yet checked

The slippage failure waits on a decision about the standard: the suite
matches the `vaultSlippageExceeded` text, and if the standard moves to a
structured error, the check moves with it.

Partial fills are checked only through `shortfall`: their order for a vault
declaring `oldest-first` or `pro-rata`, and their reclaim if `reclaim` is
given, so the rule that requests sharing an id fill in
the same proportion isn't: how and when a vault fills in part is its own.
