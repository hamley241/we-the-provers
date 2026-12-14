CHANGES

1. [DEV-04b](docs/expert-review.md:61) implies the code checks whether Congress is in session; it has no such input. Replace with: “The model starts the clock on receipt of the latter declaration; this represents only the Congress-in-session branch. It omits the alternative start after Congress is required to assemble.”

2. [DEV-05b](docs/expert-review.md:73) says `StateAllowed` means a State “always has one Representative.” It is a predicate that always permits one, while potentially permitting more. Replace with: “Under `StateAllowed`, an allocation of one Representative is always permitted.”

3. [DEV-10](docs/expert-review.md:104) still lacks the separately requested classifier question; optional R5 is not a substitute. Add: “Separately, is it acceptable that the caller decides whether a qualifying election means a regular nationwide election, any general House election, or a special election?”

4. [R6](docs/expert-review.md:156) does not state the leap-day choice and combines three independently answerable choices. Replace it with separate items:

   - **R6a:** `inTime` includes the seven-year endpoint.
   - **R6b:** For a 29 February submission, the model accepts 28 February seven years later and rejects 1 March.
   - **R6c:** The model starts from Congress’s proposal date, not later transmission to the States.

   Give R1–R5 and R6a–R6c separate rows in the reply form instead of one “R1 to R6” row.

P2 is accurate: `threeFourths yes n := 3 * n ≤ 4 * yes`, so exactly three-fourths suffices.