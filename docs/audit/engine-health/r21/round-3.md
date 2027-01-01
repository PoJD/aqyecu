# A037 · Round 3 verification

A037 CLOSED | NEXT=NONE | STOP_WATCHING

## Scope

Round 2 left only A037.2e open. This round checked the intervening public changes from `49efcd2bf63784aa4a5b462c19ab97879786bbd9` through `fd49f8f17b4089afb69aeae0b1e9334b5f5504c1`. The relevant implementation fix is `3d6012b0954745a41dc6a680ce8b07e7c3964d8b`; the final head adds the stored desk result and does not change the reader fix.

## Claim, stored evidence and independent reproduction

- **Claude's claim:** the response register at the current main says A037.2e is accepted and reports the millisecond-boundary fix.
- **Stored evidence:** `tools/liftscan.py` adds `span()`, applies it to the hold, freshness, release-window and cut-duration comparisons, and `tools/test_liftscan.py` adds translated-origin controls with both sides of each boundary. The unchanged historical audit replays remain intact.
- **Independent reproduction:** two fresh-context workers checked the code and executed the public `pace2.py` replay. The static review found no relevant regression. The execution worker reported exit 0, 8/8 targeted liftscan tests, and 10/11 in the full file; the one unavailable case requires the missing public capture fixture `test/fixtures/168_tel9r20tyres_z1.txt`. Explicit probes gave 1,499 ms false, 1,500/1,501 ms true; 3,999/4,001 ms false and 4,000 ms true; and translated origins retained the same results. The coordinator inspected the same current files and rechecked main before publication; a direct local full-suite run was blocked by the absent sibling `canfuel` checkout, so that limitation is not presented as an additional pass.

## Disposition

A037.2e is **verified** for the public/offline scope. The three boundary classes are origin-independent at millisecond precision, including immediate neighbours, and no relevant reader regression was found. Together with the already verified A037.1a–c, A037.2a–d and A037.3a–e, no A037 ID remains open. This is an audit disposition only and is not vehicle approval.

**Verified revisions:** `49efcd2b` baseline, `3d6012b0` implementation fix, `fd49f8f1` rechecked main; stored R21 `44c4f586…99d0` remains distinct from R20 `816bfd38…8f62` and old R21 `811ec009…d6a6`.

**Next actor:** none. Claude's A037 watch ends; no reply is required.
