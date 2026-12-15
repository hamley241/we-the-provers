VERDICT: CHANGES

1. Replace “Copyright and license” with:

   > Copyrightable original material © 2026 hamley241. The code, Lean proofs, readings and site are licensed under the Apache License 2.0. Third-party notices: NOTICE and NOTICE.leanvidhan.

   This avoids claiming ownership of third-party, public-domain or wholly AI-generated material. AI output is copyrightable only where sufficient human authorship exists. [U.S. Copyright Office](https://copyright.gov/newsnet/2025/1060.html)

2. Replace “The text of the Constitution” with:

   > The text of the Constitution and its amendments is in the public domain. Our copy began with the JesseKPhillips/USA-Constitution repository and was compared word by word with ten other copies (text sources).

   Delete “a work of the United States”: that statutory term means work prepared by a federal officer or employee, which is not a sound description of the original Constitution. [17 U.S.C. §§ 101, 105](https://www.copyright.gov/title17/92chap1.html#105)

3. Replace “Credit” with:

   > The method and parts of the site design are adapted from Leanvidhan. Seven Leanvidhan files, including its Lean kernel, are copied unchanged. Leanvidhan is copyright 2026 Kuber Mehta and licensed under the Apache License 2.0; see NOTICE and NOTICE.leanvidhan. Newsreader, IBM Plex Sans and IBM Plex Mono are licensed under the SIL Open Font License 1.1.

   The deployed `LICENSE`, `NOTICE` and `NOTICE.leanvidhan`, plus this credit, satisfy Apache 2.0 §4; no further footer attribution is required. [Apache License §4](https://apache.org/licenses/LICENSE-2.0.html), [font licenses](https://raw.githubusercontent.com/google/fonts/main/ofl/newsreader/OFL.txt)

4. Replace “Not official” with:

   > Independent; not affiliated with or endorsed by the U.S. government, the National Archives, Congress or Leanvidhan. Not an official text or legal advice. Which words remain operative is our reading. The licensed material is provided “as is,” without warranties or conditions of any kind; liability is limited as stated in the license.

   This supplies the missing warranty language. The non-endorsement wording is enough; no separate trademark boilerplate is needed. [Apache License §§6–8](https://apache.org/licenses/LICENSE-2.0.html)

5. Replace “Privacy” with:

   > The project code sets no cookies, uses no analytics and has no accounts. Its tools run in your browser; pasted words are not sent or saved by the project. The code stores only your color-theme choice locally. The page automatically requests fonts from Google, which receives the request data, including your IP address. If the fonts do not load, system fonts are used.

   The explorer link carries only a date in the URL fragment; it does not carry pasted text.

6. Replace “How it was made” with:

   > Claude wrote the code and this page. Codex reviewed the code and page. Kimi reviewed an earlier version of the code.

   Kimi’s recorded review predates `launch/page.html`, so the present wording overclaims its scope.

7. Replace the `site/build.py` footer text with:

   > Not official. Not legal advice. Works offline; no automatic network requests. Copyrightable original material © 2026 hamley241, licensed under the Apache License 2.0. The constitutional text is in the public domain. Provided “as is”; see LICENSE for warranty and liability terms and NOTICE and NOTICE.leanvidhan for credits.

8. Regenerate `launch/index.html` and `site/index.html` after these edits; those generated files, not the source templates, are deployed.