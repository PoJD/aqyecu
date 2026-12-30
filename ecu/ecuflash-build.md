# Building the ecuflash this ECU is written with

For a new laptop, or if `C:\Cars\VW\ecuflash-f29` is ever lost. `flash_m59.py` runs that
build and no other: NefMoto's release locks this ECU out (`README.md`, *The ecuflash that
reads*).

**The source is NefMoto's at one commit, with two patches of ours.** Never its `main`:
upstream is rewriting the code from scratch, and nothing newer has been tried on this car.

| what | value |
|---|---|
| repository | `https://github.com/NefMoto/NefMotoOpenSource.git` |
| commit | `96e110b9fce2aef866c7b44948e1d1cfea5d8299` (10/12/2026) |
| [`ecuflash-connect-retries.patch`](ecuflash-connect-retries.patch) | `NumConnectionAttempts` 3 → 10, `TimeBetweenSlowInitForKWP2000MS` 1500 → 3000 |
| [`ecuflash-ident-answers.patch`](ecuflash-ident-answers.patch) | the ECU's answers to `1A 95`, `1A 9B`, `1A 9C` logged, the count of writes among them |
| SDK | .NET 10 (10.0.405 made the build in use), Windows x64 |

In PowerShell, this repository at `C:\Cars\VW\can-git\aqyecu`:

```
git clone https://github.com/NefMoto/NefMotoOpenSource.git C:\Cars\VW\nefmoto-src-f29
cd C:\Cars\VW\nefmoto-src-f29
git checkout 96e110b9fce2aef866c7b44948e1d1cfea5d8299
git apply --check C:\Cars\VW\can-git\aqyecu\ecu\ecuflash-connect-retries.patch C:\Cars\VW\can-git\aqyecu\ecu\ecuflash-ident-answers.patch
git apply C:\Cars\VW\can-git\aqyecu\ecu\ecuflash-connect-retries.patch C:\Cars\VW\can-git\aqyecu\ecu\ecuflash-ident-answers.patch
git status --short
dotnet publish ecuflash/ecuflash.csproj -c Release -r win-x64 --self-contained false -o C:\Cars\VW\ecuflash-f29
```

`git status` shows three files changed: `Communication/FirstWakeFlash.cs`,
`Communication/KWP2000SettingsDefaults.cs` and `Tests/FirstWakeFlashTests.cs`. A patch that
does not apply means another commit: stop.

**If the commit is no longer on GitHub**, the clone on the laptop
(`C:\Cars\VW\nefmoto-src-f29`) has it: keep that directory when the laptop is replaced, or
at least the built `C:\Cars\VW\ecuflash-f29`.

**Before the first write with a new build**: `python ecu/flash_m59.py check` (it starts,
and the cable is listed), then at the car, the black cable in, the ignition on, the engine
off, `python ecu/flash_m59.py probe --out DIR --slow`: it writes nothing, and the ECU has
to answer with its count of writes. The ignition off for a minute, then the write.
