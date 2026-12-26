# Inspection data

Load a headerless CSV with exactly 40 rows of 64 decimal numbers. Divide thickness by the chosen target before import. Values must be finite and between zero and five. The first row is the top edge. PassPlan exports the visible grid. PatchIQ exports JSON containing lane and segment indices starting at zero, normalized doses, the current row-major field and metrics in input, uniform, optimized order. The JSON is an analysis record only.
