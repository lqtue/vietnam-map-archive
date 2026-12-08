# Local readers on the 1:25k survey keys (8 Dec 2026, exploratory)

**Question:** can local, free readers check the agent's survey-key transcriptions, so a person sees only the doubtful fields?
**Answer:** yes, as witnesses, not as readers. On 7 sheets (36 sectors): PP-OCRv6 (PaddleOCR 3.8, lang fr) reads the
printed lines faithfully and invents nothing, but gives no structure and garbles ditto marks; its line confidence was
0.92 on a line with a wrong digit ("1903-0s"). Qwen3-VL-4B 4-bit gives a clean table on simple keys, but on two-column
keys it swaps sector letters, drops the right column, and on a faint scan (Lach Truong) it made up names.
The agent's surveyor name is found in PP-OCR's text for 30 of 36 sectors. The other 6 are the fields a person should
see: Lach Truong a-d (faint scan; both local readers fail) and Gia Binh (W) f, g, where PP-OCR and Qwen both read
"Goulut" and "Dare" against the card's "Goulet" and "Darc". Two local readers agreeing against the card suggests the
card is wrong there; only a person can say.
**So what:** the scout card's page shrinks from 16 blocks to about 6 one-field items. Agreement is not proof: the
substring test is loose and two readers can share an error, so the rate of wrong fields that pass must be measured on a
blind sample with planted errors before any claim (the tick-reader method).

Speed on the 8 GB M1: PP-OCR 5-15 s, Qwen 10-15 s per margin. Venv: `~/Work/Projects/vma-snapshots/261208-local-ocr-venv`.
Script: `scripts/indochine25k/local_ocr_keys.py run|diff`. The `*-in.png` crops are third-party images: local only, not committed.

## The one-field page (8 Dec, Tuệ, 7 items, 49 s of answering)
- Plant (Quynh Coi h shown as "Mussard"): refused. One field per item works where the 16-block page did not.
- Gia Binh f: **Goulut** (both local readers right, the agent's card wrong; card fixed).
- Gia Binh g: **Darc** (the card right; **both local readers wrong in the same way**, c/e). Two readers agreeing is
  not proof: shared errors happen, here 1 of the 2 fields where they agreed against the card.
- Lach Truong a-d: can't tell, all four. The margin crops are downsampled to 1,500 px; a full-resolution crop is the
  next try before calling the sheet unreadable.
