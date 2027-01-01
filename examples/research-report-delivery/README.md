# Research report delivery · one offline gate

Three independent research-report failures can look harmless in a spreadsheet:
a date silently changes to agree with its weekday; a repeated coordinate label
does not identify a unique measurement; a one-sided binomial confidence interval
points in the opposite direction.

This is a reproducible, **no-install** acceptance trial using three existing
open-source receipts. The 53 source cases are invented; the native results
are actual library outputs from Pendulum 3.3.0 (28 dates), xarray 2026.12.0
(9 label-only outputs, including two wrong infinity locations), and statsmodels
0.15.0 (16 exact beta intervals). The accepted delivery is captured from the
independent date/coordinate adapters and correctly directed beta controls.
No file in the bundle is changed during verification.

Extract the ZIP and run in its folder with Python 3.10+:

```sh
python -S -B test_verify.py
python -S -B verify.py approved.json accepted.json --plan-sha256 1042512130db5eb70ac18145af086551b6750d0b648dd6a0554dd2a57ec8a5cf
python -S -B verify.py approved.json native.json --plan-sha256 1042512130db5eb70ac18145af086551b6750d0b648dd6a0554dd2a57ec8a5cf
```

Expect 53/53 accepted for the first report and 0/53 for the second. The
label-only delivery intentionally fails the richer contract, even when the
native labels are correct. Tests independently swap each of the three groups.
Exit 0 means accepted, 1 means mismatch, 2 means invalid evidence.

For real work, construct the independently approved JSON **before** accepting
the delivered report. Choose explicit weekday convention, coordinate positions
and one-sided beta interval method. Each field's declared limitations apply:
civil dates only, bounded eager real-valued arrays with explicit labels,
1–200 binomial trials and exact beta intervals. This is not a general
scientific validity assessment. Test input data stays on your computer.

`sources.json` records exact commit links and byte hashes of the three
unmodified MIT-licensed receipt modules. The original licenses are included.
This convenience bundle is independent of the 43 registered source-archive
trials and does not add a registry entry.
