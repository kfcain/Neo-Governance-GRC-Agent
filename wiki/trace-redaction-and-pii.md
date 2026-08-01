# Trace Redaction and PII

Traces often contain the most sensitive payload in the company: customer prompts, retrieved documents, tool arguments with secrets.

## Controls

1. Client-side anonymizers where available
2. **Collector-side** transform processors stripping `gen_ai.prompt` / completion / secret-bearing attributes
3. Tokenization / hashing of identifiers retained for join keys
4. Sampling policy: 100% for high-risk / policy overrides; lower for benign traffic
5. Access control on trace stores equal to production data class

## Evidence of redaction

A redaction report is itself an evidence artifact: which attributes stripped, ruleset version, collector config hash. That proves the privacy control operated — not just that a policy PDF exists.
