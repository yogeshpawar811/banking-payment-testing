# 150 banking interview questions

## 1. Explain near-real-time processing in FPS.
FPS is designed for near-real-time transfers.

## 2. Explain outbound debit in FPS.
Outbound settlement reduces the simulated customer balance.

## 3. Explain inbound credit in FPS.
Inbound settlement increases it.

## 4. Explain duplicate reference in FPS.
Identical initiation returns the existing payment; changed payload conflicts.

## 5. Explain rejection in FPS.
Reject before submission without ledger movement.

## 6. Explain settlement in FPS.
Settlement posts a balanced journal.

## 7. Explain return in FPS.
Full return posts compensating entries.

## 8. Explain insufficient funds in FPS.
Reject settlement if balance would become negative.

## 9. Explain limits in FPS.
Limits are fictional configurable constants.

## 10. Explain reconciliation in FPS.
Compare settled references and amounts.

## 11. Explain gross settlement in CHAPS.
CHAPS uses real-time gross settlement in the real scheme.

## 12. Explain high value in CHAPS.
High-value use is common; no official minimum is assumed.

## 13. Explain maker in CHAPS.
Maker initiates.

## 14. Explain checker in CHAPS.
Checker approves independently.

## 15. Explain self approval in CHAPS.
Same actor cannot approve.

## 16. Explain pending state in CHAPS.
CHAPS starts pending approval.

## 17. Explain submission in CHAPS.
Only approved payments can submit.

## 18. Explain cutoffs in CHAPS.
Real cutoffs are not implemented.

## 19. Explain return in CHAPS.
Full simulated reversal is supported.

## 20. Explain audit in CHAPS.
Production needs immutable actor audit records.

## 21. Explain batch processing in Bacs.
Bacs is batch-oriented.

## 22. Explain Direct Credit in Bacs.
Direct Credit pushes funds to recipients.

## 23. Explain Direct Debit in Bacs.
Direct Debit collects under authorization.

## 24. Explain business days in Bacs.
Demo excludes weekends only.

## 25. Explain submission day in Bacs.
Demo starts on supplied date.

## 26. Explain settlement day in Bacs.
Demo settles two weekdays later.

## 27. Explain mandate in Bacs.
Active mandate required for debit.

## 28. Explain cancellation in Bacs.
Cancellation blocks settlement.

## 29. Explain unpaid collection in Bacs.
Insufficient funds raises a rule error; formal unpaid messages are absent.

## 30. Explain holidays in Bacs.
UK holidays are not implemented.

## 31. Explain double entry in Ledger.
Each journal has equal debit and credit.

## 32. Explain customer liability in Ledger.
Customer deposits are liabilities to the bank.

## 33. Explain settlement asset in Ledger.
Settlement asset is the offset account.

## 34. Explain debit in Ledger.
Outbound debits customer liability.

## 35. Explain credit in Ledger.
Outbound credits settlement asset.

## 36. Explain opening balance in Ledger.
Initial balance is synthetic.

## 37. Explain closing balance in Ledger.
Closing balance reflects net customer movement.

## 38. Explain compensation in Ledger.
Return adds reverse entries.

## 39. Explain atomicity in Ledger.
Engine lock protects in-process updates; database persistence is separate.

## 40. Explain minor units in Ledger.
Integer pence avoids binary float rounding.

## 41. Explain missing reference in Reconciliation.
Expected reference absent externally.

## 42. Explain unexpected reference in Reconciliation.
External reference absent internally.

## 43. Explain amount mismatch in Reconciliation.
Same reference with different amount.

## 44. Explain duplicate external record in Reconciliation.
Dictionary input cannot detect duplicates; production needs record lists.

## 45. Explain statement in Reconciliation.
Statement filters customer journal entries.

## 46. Explain settlement record in Reconciliation.
Match original settled payment amount.

## 47. Explain return record in Reconciliation.
Return reconciliation is not separately implemented.

## 48. Explain exception queue in Reconciliation.
Exception queue is not implemented.

## 49. Explain matching in Reconciliation.
Compare reference and amount.

## 50. Explain audit trail in Reconciliation.
Production needs durable event and actor history.

## 51. Explain pain.001 in XML.
Customer credit transfer initiation.

## 52. Explain pain.002 in XML.
Customer payment status report.

## 53. Explain pain.008 in XML.
Customer direct debit initiation.

## 54. Explain pacs.008 in XML.
FI customer credit transfer.

## 55. Explain pacs.009 in XML.
FI credit transfer.

## 56. Explain pacs.002 in XML.
FI payment status report.

## 57. Explain pacs.004 in XML.
Payment return.

## 58. Explain camt.053 in XML.
Bank-to-customer statement.

## 59. Explain camt.054 in XML.
Debit or credit notification.

## 60. Explain camt.056 in XML.
Cancellation request; examples are synthetic envelopes, not official schemas.

## 61. Explain fixtures in Testing.
Create fresh Bank per test.

## 62. Explain parameterization in Testing.
Exercise scheme, direction and amount combinations.

## 63. Explain boundary in Testing.
Test zero, exact balance and limit plus one.

## 64. Explain negative in Testing.
Reject invalid amount or mandate.

## 65. Explain state transition in Testing.
Reject settlement before submission.

## 66. Explain concurrency in Testing.
Competing requests cannot overspend.

## 67. Explain idempotency in Testing.
Replay settlement without second debit.

## 68. Explain database assertion in Testing.
Query persisted grouped journal totals.

## 69. Explain test isolation in Testing.
Unique database run IDs isolate workers.

## 70. Explain coverage in Testing.
Measure executed code, not correctness alone.

## 71. Explain role checks in Security.
Checker role and different actor required.

## 72. Explain identity in Security.
Actor strings are synthetic.

## 73. Explain authorization in Security.
No production access control.

## 74. Explain authentication in Security.
Dashboard has no authentication and is local demo only.

## 75. Explain XML entities in Security.
Reject declaration markup and oversized XML.

## 76. Explain input validation in Security.
Strict integer amounts and known schemes.

## 77. Explain secrets in Security.
No real credentials in repository.

## 78. Explain dependency audit in Security.
pip-audit checks known dependency findings.

## 79. Explain synthetic data in Security.
All records are fictional.

## 80. Explain least privilege in Security.
Production requires scoped service identities.

## 81. Explain retry in Reliability.
Replay same reference for idempotent operations.

## 82. Explain timeout in Reliability.
Timeout injection not implemented.

## 83. Explain unknown outcome in Reliability.
Unknown outcome workflow not implemented.

## 84. Explain duplicate settlement in Reliability.
Repeated settled reference returns existing payment.

## 85. Explain overspending in Reliability.
Balance check under lock prevents negative balance.

## 86. Explain locking in Reliability.
RLock protects a single process.

## 87. Explain rollback in Reliability.
Database transaction rolls back on exception.

## 88. Explain durability in Reliability.
Journal snapshot persists; engine state is not durable.

## 89. Explain recovery in Reliability.
Restart recovery is not implemented.

## 90. Explain event consistency in Reliability.
Journal entries are added together in memory.

## 91. Explain Docker in Delivery.
Container packages the demo.

## 92. Explain Compose in Delivery.
Compose starts database and test runner.

## 93. Explain PostgreSQL in Delivery.
Persist balanced journal snapshots.

## 94. Explain CI in Delivery.
GitHub Actions runs tests with a database service.

## 95. Explain Allure in Delivery.
Raw Allure results are exported.

## 96. Explain JUnit in Delivery.
JUnit XML records outcomes.

## 97. Explain parallel workers in Delivery.
Two xdist workers run isolated cases.

## 98. Explain audit gate in Delivery.
Audit failure blocks CI.

## 99. Explain dependency pins in Delivery.
Exact dependency lock not yet committed.

## 100. Explain release evidence in Delivery.
Use actual run logs, not planned counts.

## 101. Explain registration in Mandates.
Create unique mandate reference.

## 102. Explain active status in Mandates.
Active mandates permit collections.

## 103. Explain cancelled status in Mandates.
Cancelled mandates block settlement.

## 104. Explain duplicate mandate in Mandates.
Reject duplicate registration.

## 105. Explain unknown mandate in Mandates.
Reject collection without active mandate.

## 106. Explain collection eligibility in Mandates.
Check at initiation and settlement.

## 107. Explain amendment in Mandates.
Amendment not implemented.

## 108. Explain service user in Mandates.
Service user identity not modeled.

## 109. Explain payer consent in Mandates.
Consent is assumed synthetic, not captured.

## 110. Explain refund in Mandates.
Full payment reversal is not a Direct Debit Guarantee implementation.

## 111. Explain initiation in Lifecycle.
Create validated payment record.

## 112. Explain validation in Lifecycle.
Check scheme, direction and amount.

## 113. Explain approval in Lifecycle.
CHAPS requires checker.

## 114. Explain submission in Lifecycle.
Only approved payments submit.

## 115. Explain settlement in Lifecycle.
Post balanced journal on due date.

## 116. Explain rejection in Lifecycle.
Reject approved or pending payment.

## 117. Explain return in Lifecycle.
Reverse settled payment once.

## 118. Explain reservation in Lifecycle.
Funds reservation not implemented.

## 119. Explain clearing in Lifecycle.
Clearing is abstracted by submit and settle.

## 120. Explain terminal state in Lifecycle.
Returned and rejected are terminal in the demo.

## 121. Explain engine in Architecture.
Bank class owns state transitions.

## 122. Explain adapter in Architecture.
Scheme behavior is conditional policy, not separate adapters.

## 123. Explain API in Architecture.
FastAPI exposes a read-only demo endpoint.

## 124. Explain dashboard in Architecture.
Button runs a fresh synthetic FPS scenario.

## 125. Explain database snapshot in Architecture.
PostgreSQL stores journal rows only.

## 126. Explain in-memory state in Architecture.
Payments and mandates are in memory.

## 127. Explain process lock in Architecture.
Lock is not distributed.

## 128. Explain scheme policy in Architecture.
Limits and dates are fictional.

## 129. Explain test oracle in Architecture.
Expected balance and journal sums independently asserted.

## 130. Explain production gap in Architecture.
No real scheme connectivity.

## 131. Explain sort code in UK banking.
UK bank routing identifier; not modeled.

## 132. Explain account number in UK banking.
Account identifier; not modeled.

## 133. Explain GBP in UK banking.
Amounts represented in pence.

## 134. Explain FPS versus CHAPS in UK banking.
FPS near real time; CHAPS gross settlement.

## 135. Explain Bacs versus FPS in UK banking.
Bacs batch versus FPS near real time.

## 136. Explain RTGS in UK banking.
Real-time gross settlement settles individually.

## 137. Explain Direct Credit payroll in UK banking.
Direct Credit can support payroll.

## 138. Explain Direct Debit collection in UK banking.
Direct Debit collects authorized funds.

## 139. Explain scheme certification in UK banking.
No certification claimed.

## 140. Explain bank holiday in UK banking.
Weekend-only calendar is insufficient for production.

## 141. Explain project scope in Interview.
Synthetic UK payment lifecycle and test suite.

## 142. Explain business risk in Interview.
Duplicate debit and overspending are key risks.

## 143. Explain test strategy in Interview.
Test states, financial invariants and failure paths.

## 144. Explain defect example in Interview.
Self approval should be rejected.

## 145. Explain concurrency evidence in Interview.
Two simultaneous debits: only one can succeed if funds insufficient.

## 146. Explain financial invariant in Interview.
Total debit equals total credit.

## 147. Explain XML limitation in Interview.
Synthetic envelopes are not ISO XSD validation.

## 148. Explain database limitation in Interview.
Journal persistence is not a full transactional banking database.

## 149. Explain dashboard limitation in Interview.
Dashboard runs one isolated FPS example.

## 150. Explain next improvement in Interview.
Add durable state, authenticated actors and official schema validation.
