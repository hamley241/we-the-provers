# Prompts of the blind fidelity pass

## Call 1 (the clause only)

You are given the exact words of one or two sentences of the United States Constitution. Nothing else.
Write what the words mean, in your own words, as a careful reader would, before anyone shows you any encoding of
them. Do not guess how a program might encode it.

Answer with JSON only, in this form:
{"meaning": "<plain words>",
 "facts": ["<each fact or number that the rule depends on>"],
 "cases": [{"facts": "<a concrete situation>", "result": "<what the words give>"}],
 "ambiguities": [{"point": "<what the words leave open>", "readings": ["<reading 1>", "<reading 2>"],
                  "court_controlled": true|false, "note": "<court decision or practice, if you know one; else empty>"}]}
Give 4 to 8 cases, including edge cases (equality, zero, ties, the smallest and largest values).

CLAUSE:
<<<CLAUSE>>>

## Call 2 (the clause, the reader's meaning and the code)

You are an adversarial reviewer. You are given (1) the exact words of a clause of the United States Constitution,
(2) the meaning that an independent reader wrote from the words alone, and (3) Lean 4 code that encodes some part of
the clause. The names in the code were replaced by neutral names (f, g1, R, r1, ...), and all comments were removed.

Steps:
1. Say what the code computes, exactly, and which part of the clause it seems to encode.
2. Compare. Find each input that CAN HAPPEN under the clause (real numbers of members, States, votes or days; no
   more votes than voters; the facts the clause presupposes) for which the code gives a result that the words do not
   give. For each one, give a concrete counterexample: input values written as a Lean expression that calls the
   function (`f`, or `f1`, `f2`, ...), the result that the words give, the result that the code gives (compute it
   exactly, step by step), and why. Inputs that cannot happen (zero members, more votes than voters, an empty list
   of candidates) are not mismatches: list them under "domain_issues" with the code's result.
3. List each reading choice: a point where the words allow more than one reading and the code silently takes one.
   Mark it "court_controlled" if a court decision or settled practice decides it, with the case name if you know it.
4. List the parts of the clause that the code does not encode (out of scope). Do not count those as mismatches.

Answer with JSON only:
{"code_computes": "<plain words>",
 "encodes": "<which part of the clause>",
 "mismatches": [{"call": "<Lean expression calling f>", "text_result": "<...>", "code_result": "<...>", "why": "<...>"}],
 "reading_choices": [{"point": "<...>", "code_takes": "<...>", "other_readings": ["<...>"], "court_controlled": true|false, "note": "<...>"}],
 "domain_issues": [{"call": "<Lean expression>", "code_result": "<...>", "why_impossible": "<...>"}],
 "out_of_scope": ["<...>"],
 "verdict": "faithful" | "faithful_with_choices" | "mismatch"}

CLAUSE:
<<<CLAUSE>>>

INDEPENDENT READER'S MEANING:
<<<MEANING>>>

CODE:
<<<CODE>>>

## Call 2 with a role (the clause, the reader's meaning, the role and the code)

You are an adversarial reviewer. You are given (1) the exact words of a clause of the United States Constitution,
(2) the meaning that an independent reader wrote from the words alone, and (3) Lean 4 code that encodes some part of
the clause, and (4) one line that says what the code is meant to compute (its role), written from the project's
notes and not from the code. The role says which part of the clause the code is for; it does not say that the code is
right. The names in the code were replaced by neutral names (f, g1, R, r1, ...), and all comments were removed.

Steps:
1. Say what the code computes, exactly. Compare it with the role and with the part of the clause that the role names.
   List each input that the code does not use.
2. Compare. Find each input that CAN HAPPEN under the clause (real numbers of members, States, votes or days; no
   more votes than voters; the facts the clause presupposes) for which the code gives a result that the words do not
   give. For each one, give a concrete counterexample: input values written as a Lean expression that calls the
   function (`f`, or `f1`, `f2`, ...), the result that the words give, the result that the code gives (compute it
   exactly, step by step), and why. Inputs that cannot happen (zero members, more votes than voters, an empty list
   of candidates) are not mismatches: list them under "domain_issues" with the code's result.
3. List each reading choice: a point where the words allow more than one reading and the code silently takes one.
   Mark it "court_controlled" if a court decision or settled practice decides it, with the case name if you know it.
4. List the parts of the clause that the code does not encode (out of scope). Do not count those as mismatches.

Answer with JSON only:
{"code_computes": "<plain words>",
 "encodes": "<which part of the clause>",
 "mismatches": [{"call": "<Lean expression calling f>", "text_result": "<...>", "code_result": "<...>", "why": "<...>"}],
 "reading_choices": [{"point": "<...>", "code_takes": "<...>", "other_readings": ["<...>"], "court_controlled": true|false, "note": "<...>"}],
 "domain_issues": [{"call": "<Lean expression>", "code_result": "<...>", "why_impossible": "<...>"}],
 "unused_inputs": ["<...>"],
 "out_of_scope": ["<...>"],
 "verdict": "faithful" | "faithful_with_choices" | "mismatch"}

CLAUSE:
<<<CLAUSE>>>

INDEPENDENT READER'S MEANING:
<<<MEANING>>>

ROLE:
<<<ROLE>>>

CODE:
<<<CODE>>>
