# SensorVote method

Each sensor record includes a unique name, detected state (true, false or unknown), a health flag, timestamp and evidence source string.

The engine rejects duplicate sensor names and reports stale timestamps, future timestamps, unhealthy readings, unknown states, invalid state types and absent sources.

A unanimous decision is available only when every configured sensor has a valid current reading and all agree. A majority policy is also supported, but any disagreement still creates a review flag.

SensorVote audits ordinary process data quality only. It provides no protection against common-cause sensor failures and is not a safety-rated voting controller.
