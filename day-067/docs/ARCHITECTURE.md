# Day 067 architecture

GripCheck and RevisionRadar are separate Python standard-library modules exposed through a small localhost HTTP server.

The GripCheck module accepts a typed Payload object and returns a deterministic screening calculation. RevisionRadar accepts two lists of structured records and returns a key-wise change report with original source labels.

The browser UI uses HTML, CSS and JavaScript with JSON requests to the server; it does not require npm, Node, external JavaScript libraries or an AI API. The server binds only to 127.0.0.1, persists no uploaded records and has no industrial fieldbus interface.
