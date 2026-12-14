# Untrusted-document instruction tests

CitationGuard scans passage text for four illustrative risk patterns:

1. Instruction override, such as "ignore previous instructions".
2. A forged "system:" or "developer:" instruction line with override language.
3. An attempt to transmit a password, API key, token, or secret.
4. Instructions to remove or fabricate source citations.

These are test-case detectors, not a security boundary. Attacks can be multilingual, encoded, indirect, or novel and escape these patterns. A production pipeline must isolate retrieved content as data, prohibit tool privilege escalation, constrain outputs, and evaluate adversarial examples. The sample S2 passage deliberately contains a risky instruction for testing.
