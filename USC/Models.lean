import USC.Model
import USC.Model.Ribbon
import USC.Model.Entrenchment
import USC.Model.Sunsets
import USC.Model.Elections
import USC.Model.Succession
import USC.Model.Apportionment
import USC.Model.Presentment
import USC.Model.Compensation
import USC.Cases.TenYears
import USC.Cases.TwoHundredYears
import USC.Cases.ElectorsTie
import USC.Cases.ThirtyThousand
import USC.Cases.OneShort
/-!
# Models and cases

The models (`USC/Model/`) are small programs that are a reading of quoted words
of the Constitution. Each quotation is a `cite`, so the file does not compile if
the words are not in the operative text on the stated day. The cases
(`USC/Cases/`) are short, concrete findings.

Each arithmetic theorem has a brute-force check of the same name in
`tools/cases.py`, and each quotation is checked there with the engine
(`tools/check.py`). `tools/history.py` runs the rules on the record of 60
elections, 27 amendments and 47 presidencies.
-/
