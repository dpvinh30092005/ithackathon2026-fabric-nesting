---
name: project-coding
description: Implement or review software, algorithm and research projects through source-backed approval gates, incremental slices, ownership and SOLID, regression discipline, verified evidence and applicable architecture, security, integration and UI conventions.
---

# General Project Coding Skill — v1.0

This reusable coding and PR-review guide applies to applications, services, libraries, command-line solvers, research/optimization tools and other software projects. It does not replace authoritative requirements (SRS, contest rules, specifications), approved architecture/service ownership, feature contracts or nonconflicting scoped `AGENTS.md` instructions. Feature-specific rules remain feature-specific. Examples are illustrative, not approved product requirements or compiled repository code.

### Applicability and project profile (read before applying technical conventions)

The approval, scope, evidence, regression, preservation, security, correctness and handoff gates in this skill are mandatory across projects. Technical sections retain detailed checks from a layered .NET/distributed-system setting; apply them when that technology or responsibility is actually present. Do not introduce web APIs, authentication, five separate projects, CQRS, a broker, a database, a scheduler or UI merely to satisfy a skill. For a CLI/algorithm project, map responsibilities to existing input/output, orchestration, pure computation, storage (if any), adapters and validation boundaries. For other languages/frameworks, apply equivalent guarantees and approved conventions; do not mechanically translate framework APIs. Inapplicable checks must be identified with a reason, not silently skipped. Where an existing project convention conflicts with a technical preference here, surface the conflict and obtain a decision before changing the convention. No new architecture, dependencies or infrastructure are authorized by this skill alone.

Establish the following project profile from current approved records and the actual repository before proposing work (record in the task plan/handoff, not as an unsolicited repository edit):

| Profile item | Resolve from current project |
|---|---|
| Authority | Requirements/specification, ADRs, feature contracts, approver, scoped agent instructions |
| Scope and state | Repository, branch, full SHA, worktree, current checkpoint and previously approved slices |
| Stack and boundaries | Language/runtime/version, actual modules/layers, canonical owners, installed dependencies |
| Correctness | Business or mathematical invariants, input/output contract, official checker/oracle, tolerance, error/penalty rules |
| Performance | Baseline, workloads/fixtures, ranking/objective order, time/memory/CPU limits, measurement method |
| Security and integration | Actor/permission/freshness rules, approved transport, persistence/concurrency, recovery, if applicable |
| Verification | Test commands, evidence already accepted, target environments, allowed side effects, rollout/submission gates |
| Delivery | Approved file layout, documentation, Git/issue tracker permissions, manual acceptance owner |

Unknown items remain unverified, not invented defaults. Use the smallest applicable architecture. Do not transfer product-specific values, service names, event schemas, token lifetimes, permissions or deployment assumptions from examples into a new project.

**Shared guidance:** Slice-first implementation, SOLID/ownership discipline, explicit escalation of exceptional-case designs, and event-driven execution preferences are retained. This is not retroactive approval to change existing contracts, schedulers or infrastructure.

**Source organization:** One C# named type per source file, plus extract-when-touched migration of legacy multi-type files, is an explicit convention for C# projects (see Section 2). For other languages, follow the approved equivalent organization; no arbitrary file-splitting requirement. This is not approval to redesign domain models or contracts.

**Mandatory approval:** A source-backed implementation/refactoring/cleanup plan must be presented to and **explicitly approved by the requesting user before any code or related project-file changes**. The plan must explain its decision logic, actual evidence, assumptions, possible flaws, alternatives, affected existing call paths, regression-test strategy and residual risks. Approval of a goal or architecture is not silent approval of an agent's particular implementation plan. This strengthens the architecture approval gate and slice-first verification rules; it does not override more restrictive project safety rules.

## 1. Authority and efficient context loading

Follow the current user task and explicit approved decisions over conflicting older project guidance. Preserve all nonconflicting AGENTS.md instructions. Record conflicts instead of silently rewriting history. Never promote an AI recommendation, sample implementation or passing test into a product decision.

### Mandatory implementation-plan review and user approval — stop before editing

**Plan first, obtain explicit approval, then implement.** This applies to feature development, bug fixes, refactoring, cleanup, legacy extraction/removal, shared contracts, test/code changes, configuration, schema and integration changes. A broad instruction such as "implement feature X", an approved product requirement, or an approved architectural direction **does not approve a particular code-change plan**. Do not silently implement a plan because it seems obvious, safe, minimal or already follows this skill. If the user previously approved the **exact proposed implementation plan** for the current scope, refer to that approval; do not ask for redundant approval of unchanged details.

**Pre-approval mode:** Inspect current source and requirements, trace dependencies, investigate call paths, inspect tests, and prepare the plan. Present the plan for review, explicitly ask for the user's approval, and **stop before changing repository files or executing mutating operations**. Do not create/edit/delete production code, tests, schemas, config, API/event contracts, documentation or other project artifacts under the proposed plan until approval. Do not stage, commit, push, deploy or migrate databases without separately granted authorization. Read-only inspection and analysis may continue. When tests or probes have side effects, disclose them and obtain the necessary authorization before running them.

Every proposed plan must include enough **plain-language, source-backed engineering reasoning** for the user to understand and challenge it, rather than only a file list or conclusory recommendation:

1. **Objective and scope:** Business problem, success criteria, exact in-scope and out-of-scope changes, and the user-visible outcome. Clearly label what is already approved versus newly proposed.
2. **Current behavior and evidence:** Actual branch/HEAD/worktree, relevant code locations and call paths, how the existing system works, what demonstrably fails or is duplicated, and why the change is necessary. Separate observed source facts from inferences, test-double results and unverified deployment assumptions.
3. **Proposed solution and decision rationale:** Implementation steps in execution order, service owners and affected files/layers; why the smallest chosen approach meets the invariants; existing functionality to reuse; meaningful alternatives and why they were not selected. Explain cause and effect and concrete tradeoffs without asserting undocumented guarantees.
4. **Assumptions, unknowns and potential flaws:** List each material assumption as **verified** or **unverified**, its owner/evidence, and how it will be validated. Explicitly examine likely weaknesses, compatibility breaks, race conditions, message loss/replay, security boundaries, financial/data integrity, failure/recovery, and deployment limitations **as applicable to the actual change**, not as speculative demands for infrastructure.
5. **Existing-code impact and regression risk:** Identify all affected producers, consumers, callers and user journeys; distinguish new behavior from behavior that must remain unchanged. Supply the shared-code impact matrix defined below, with HIGH/MEDIUM/LOW risk, mitigations and test owners.
6. **Verification and rollback:** Targeted new-feature and **existing-call-path regression** tests, baseline checks where feasible, relevant DB/broker/API/FE integration evidence, expected outcomes, tests delegated to the user, rollout/compatibility requirements and a rollback or safe-disable approach proportionate to risk.
7. **Decision request and blockers:** Specific questions or unresolved material choices, independent approved work, proposed slices/checkpoints, criteria for stopping, and a conspicuous **"AWAITING USER PLAN APPROVAL — NO CHANGES APPLIED"** status. Do not present a preferred option as already approved.

If the task is very small, the plan may be short, but it must still state what will change, why, what existing behavior might be affected, how it will be verified, and seek approval. Larger or shared-code changes require the full impact analysis. The user may revise, reject or partially approve the plan; execute **only the explicitly approved subset**. After approval, show a brief approval/scope checkpoint, make changes incrementally, and keep source-level findings aligned with the plan.

**Material change after approval:** If implementation uncovers an unanticipated shared consumer, destructive migration, contract incompatibility, financial/capacity/security issue, new infrastructure need, or materially different approach, **stop that affected work, explain the new evidence/risks, revise the plan and request approval again**. Continue only separately approved, independent work. A failed test does not authorize an unplanned rewrite. Do not use a general "fix whatever is needed" instruction to bypass this approval gate.

### Architecture/direction approval gate

If a requested feature or code change requires an architectural, cross-service, security, data-ownership, integration, or shared implementation direction that is **not already established by this guide or another approved project contract**, do not silently choose a one-off design and continue.

Instead:

1. stop before implementing the unapproved architectural part;
2. propose a reusable/shared implementation strategy rather than a feature-only workaround;
3. explain the viable choices, costs, benefits, operational implications, and effects on code health/maintainability;
4. identify which existing services/modules/contracts would be affected;
5. distinguish work that can proceed independently from work blocked by the decision; and
6. require explicit user/project-lead approval before implementing that new direction.

This architecture gate is **additional to** the mandatory implementation-plan approval above: a previously approved architecture does not itself authorize the specific set of edits. Do not block independent read-only analysis or implementation that already has its own explicit approved plan. Do not treat an agent recommendation as approved merely because it appears cleaner or more enterprise-like.

Read applicable root/nested AGENTS.md and relevant linked skills. Search the actual tree before assuming paths. Start with documentation indexes/headings, then read only sections needed for the feature. Read complete relevant methods and DI registrations to understand behavior. Expand reads when dependencies require it.

| Task | Read first | Trace in source |
|---|---|---|
| API/use case | Current requirement/module, permission matrix, API contract | Controller, input/command, validator, behaviors, handler, response |
| Authorization | Authorization ADR, operation classification matrix, permissions, applicable local security/revocation rules | Token issue/validation, actor adapter, authoritative stores, invalidators |
| Persistence | Entity/schema/mapping, migration policy | Repository, tracking, UoW, transaction and competing writers |
| Errors/logging | Approved envelope/code catalogue, observability rules | MVC/auth result producers, exception handlers, logging registration |
| Integration event | Service ownership, event/audit contract | Scoped publisher, outbox context, topology, relay and consumers |
| Algorithm/optimization | Problem specification, official checker, baseline, input/output contract, resource limits | Parser, representations, objective, search, validation, serialization, benchmark runner |
| CLI/library/tooling | Public interface, input/output format, supported platforms, dependency policy | Entry point, options, callers, error/exit behavior, file/process effects, tests |

Inspect the **local Git checkout** before relying on repository state. At minimum record the current branch/HEAD and working-tree provenance (for example `git status --short --branch --untracked-files=all` and `git rev-parse HEAD`). Locate current requirement/architecture paths from the local tree rather than hard-coding stale versions. Do not fetch, switch, reset, clean, stage, commit or push merely to establish context unless the task explicitly authorizes it. Historical review reports establish leads, not current test evidence.

Ask only about unresolved material behavior/contracts. Continue read-only investigation or work under an already explicitly approved plan; do not start unapproved changes. Do not reset, overwrite, stage, commit, push, deploy, or mutate shared databases without task authorization. Preserve unrelated changes.

### Slice-first implementation and exceptional-case escalation

For **every coding task**, follow the mandatory plan-review/approval gate above. For a nontrivial task, divide the *proposed* implementation into the smallest coherent, vertically testable slices. Each slice should deliver one necessary behavior using existing conventions and dependencies first. Distinguish the feature's immediate acceptance criteria from later enhancements, cross-service work and speculative hardening. Do not build an entire proposed architecture upfront merely because future edge cases are imaginable.

Before the first code change, **submit** each planned slice's **user-visible/business outcome, service owner, prerequisite, affected layers/files, indispensable invariants, shared-code/regression risks, verification method, and deferred scope** for user review. **Wait for explicit approval of the proposed plan** before implementing any slice. After approval, implement only the agreed slice, inspect what it actually requires, and report its result and remaining risks. Continue to another slice only if that slice's specific plan was explicitly approved; otherwise checkpoint and request direction. **New scope, a material plan deviation or new architecture always requires reapproval**, even within a broadly worded request. Do not make unrequested Git commits or stage/push files.

**Do not mistake deferred complexity for permission to violate correctness.** Implement established acceptance, authorization, concurrency, idempotency, immutable binding and atomic outbox requirements when the current slice depends on them. Handle failures safely and disclose unverified behavior. Only defer a protection when the scenario or additional mechanism is outside the approved contract, has an authoritative upstream owner, is already covered by an existing invariant, or requires a new design decision. A potentially severe financial, security, capacity or data-loss gap must be surfaced and fail closed where appropriate; never silently accept or conceal it.

Before adding a table, receipt, durable worker, retry state machine, coordinator, Saga, new event or abstraction *for an exceptional scenario*:

1. Trace whether the scenario can actually occur under the approved upstream and downstream contracts. Separate **one logical business event** from **at-least-once transport delivery**; neither implies the other.
2. Identify the authoritative service that owns preventing, detecting or correcting the condition. Prefer fixing/using that owner's guarantee to duplicating its responsibilities in a consumer.
3. Verify which existing aggregate, constraint, broker inbox/outbox, scheduled command or idempotent operation already handles the risk. Explain any remaining, evidenced gap and why the current slice cannot safely proceed without addressing it.
4. If additional behavior is still needed but not approved, **report it as a proposed next slice** with a minimal remedy and costs; do not implement it automatically. Keep working only on independent approved behavior.

Use this concrete escalation format rather than a vague "edge case":

> **Scenario:** In situation X, event A can occur while event B is in progress, producing outcome C. **Existing protection:** Implementation or contract Y does/does not prevent C because [source-level reason]. **Owner and impact:** Service S owns the relevant fact; C affects [entitlement, money, capacity, security, etc.]. **Proposal (not implemented):** Add slice Z, comparing the smallest viable fixes and their operational cost. **Approval needed:** [specific decision].

Do not manufacture hypothetical failures to justify feature-local infrastructure, and do not claim a case is impossible without verifying the authoritative contract and delivery semantics. Record accepted limitations, blockers and proposed slices in the task handoff.

### Existing working code, shared contracts and legacy cleanup — mandatory regression gate

**Protect functioning call paths before adding new ones.** A change must not be considered safe merely because the new feature compiles or passes isolated tests. Before editing, extracting or deleting an existing type, contract, handler, DTO, repository, API, DB mapping, event, worker or frontend helper, trace its original business purpose and **all affected existing callers/producers/consumers**, including uses beyond the current feature or service. Search actual references, DI registrations, routes, broker topology, serialization shapes, persistence mappings, historical readers/writers, UI entry points and scheduled/recovery jobs. Inspect whole relevant call paths; do not infer an unused component from a narrow symbol search alone.

Prefer the **smallest behavior-preserving change**. Reuse stable APIs, Domain transitions, canonical algorithms/calculators, authoritative persistence, approved integration events and existing workers where their invariants are proven. Do not rewrite working code for style, delete a fallback before proving its replacement, create a duplicate legacy model under a new name, or silently extend an event/HTTP/CLI/file contract. Separate **necessary behavior changes** from **mechanical extraction/refactoring**. If an approved feature requires deleting redundant code, enumerate every remaining dependent workflow and existing-data obligation, define a safe transition and a specific condition for removing any temporary compatibility layer. Preserve frozen comparison baselines and independent reference implementations explicitly required for research, even when they are not the preferred production path.

Include this matrix **in the plan before approval**, then update it with actual evidence after implementation:

| Component / changed contract | Existing call paths and consumers | Intended modification vs preserved behavior | Risk (HIGH / MEDIUM / LOW) and potential failure | Mitigation and required regression tests | Test evidence / remaining gap |
|---|---|---|---|---|---|
| Source-backed symbol / route / event | Producers, services, endpoints, screens, historical jobs | Explicit delta and what must still work | Concrete customer, money, entitlement, capacity, security or data impact | Existing + new scenarios, owner, test level | Baseline / after-change pass, fail, skip or NOT RUN |

Classify **HIGH** where a regression can affect real money, checkout, entitlements, shared event compatibility, security, irrecoverable data or scarce-capacity correctness. Propose focused checks rather than mechanically retesting unrelated systems. For a shared code change, establish pre-change baseline behavior where feasible, run the affected existing tests after the change, add focused tests for the new behavior and document any untested call paths honestly. When a shared component is modified, a passing feature-only test is **not** a regression pass.

**Payment example (illustrative, not authorization to change contracts):** Before changing `PaymentSucceededV1`, a payment-order handler, callback, invoice or transaction repository, identify existing checkout, order/reservation, notification/audit, reconciliation and all other actual subscribers/callers. Verify event routing, reference type, stable identities, wire compatibility, duplicate delivery, historical payloads, payment states and related checkout/invoice results. Prefer use-case-specific consumer/adapter changes over modifying the shared event. **No new payment event contract or changed required event fields without explicit approval.** A fix is not acceptable if it breaks already-working checkout.

Distinguish (a) unit tests and mocked-owner tests, (b) real PostgreSQL/broker integration, (c) live cross-service/provider verification, and (d) manual Postman/browser scenarios. Report exact test commands and PASS/FAIL/SKIPPED/NOT RUN, plus who owns remaining verification. Respect user-deferred manual testing. Do not assume test doubles, a successful build or earlier session claims prove current production readiness. A discovered regression must be investigated and either corrected within the **approved plan** or surfaced for renewed approval; never use it to justify a silent scope expansion.

## 2. Layer responsibilities

The following five-layer model is a detailed reference for projects that have approved this architecture. Map to existing equivalent responsibilities in other architectures (including monoliths and CLI/library/solver projects); do not create layers or projects simply to match the table. Preserve inward dependency direction, pure domain/computation, appropriate I/O boundaries and authoritative ownership. In algorithm projects, the CLI/API binds input and output, orchestration owns search/use-case flow, pure geometry/scoring/invariants belong to computation, and adapters own external checker, storage or visualization integration where present.

| Layer | Owns | Must avoid |
|---|---|---|
| API | HTTP binding/routes/status, authenticated adapter, uniform error integration, request logging, DI composition | Repository/DbContext calls in controllers; business orchestration |
| Application | DTOs, commands/queries, IMediator handlers, FluentValidation pipeline, use cases, inward-owned ports | HttpContext, SQL, concrete broker/database dependencies |
| Domain | State, pure business invariants and meaningful mutations | HTTP/EF/MassTransit dependencies or JSON serialization of snapshots |
| Persistence | EF Core/PostgreSQL, repositories/UoW, mappings, guards/transactions, outbox storage | Deciding entire use cases or administrative policy in repository services |
| Infrastructure | External integrations and port adapters, MassTransit/RabbitMQ publishing | Owning business policy or reaching into another service's DB |

API composition-root references to implementation assemblies are allowed for wiring. Dependency inversion concerns behavior ownership as well as interface placement. Keep packages scoped to their role. Infrastructure may wire Persistence through the established composition arrangement, but do not create circular dependencies. Framework-required outbox persistence types/configuration (for example MassTransit EF outbox entities, mappings and DbContext registration) belong in Persistence beside the owning DbContext, not Domain. Domain may represent business facts but must not reference transport-specific outbox entities or broker storage concerns.

Repository/service ports may be defined inward, but **Application performs I/O orchestration**. Domain receives already-resolved facts and evaluates business truth; Domain entities/services must not reach outward to repositories, HTTP services, brokers or DbContext to fetch those facts.

In projects that have approved `IMediator`, do not substitute `ISender` without an explicit decision. MediatR is in-process; RabbitMQ is cross-service. Use SignalR only for an actual approved realtime use case. Use the authoritative pricing owner for tariffs where applicable; serialize financial snapshots outside Domain while preserving the approved contract. Other frameworks must retain equivalent ownership and dependency boundaries.

### SOLID, cohesive ownership and proportional abstraction

Apply **SOLID as a decision discipline, not a class-count target**:

- **Single Responsibility:** An aggregate owns its business lifecycle; handlers orchestrate one use case; broker adapters deliver messages; the authoritative component owns its data. Do not combine settlement ownership with entitlement or create a second state machine for another owner's records. In pure computation, keep scoring, search, validation and output responsibilities distinct.
- **Open/Closed:** Extend a stable behavior at an established variation point when a real requirement warrants it. Do not pre-build provider registries, plugin frameworks or abstract base classes for hypothetical variants.
- **Liskov Substitution:** Port implementations and test doubles must honor the same contracts, failure meanings and idempotency guarantees. An unavailable adapter fails closed rather than returning a fabricated success.
- **Interface Segregation:** Keep inward-owned ports small and consumer-oriented; separate unrelated operations only when callers have genuinely different needs. Avoid both giant god interfaces and an interface per concrete class by default.
- **Dependency Inversion:** Business decisions depend on approved Application/Domain abstractions and authoritative facts, not concrete EF, HTTP, broker classes or foreign service databases.

Favor **low coupling, high cohesion and the minimum number of independently coordinated state machines**. Reuse existing repositories, outbox/inbox, Domain transitions and service contracts before creating extra entities, tables, managers or workers. Explain a new abstraction by the current slice's demonstrated responsibility or invariants, not "future-proofing" alone. Number of source files is not itself a measure of simplicity or complexity.

### C# source-file organization — one named type per file

**Required for all new C# code and for existing types used, extended or materially modified by the current task:** Put each declared named C# type in its own `.cs` file, named after the type (`BookingView.cs`, `ReadOwnBookingsHandler.cs`, `IReservationBookingRepository.cs`, `ReservationRow.cs`, etc.). This applies to classes (including static classes), records, structs, interfaces, enums and delegates. A file must not accumulate multiple unrelated named types merely because they participate in the same feature, endpoint, or use case. Do not nest a second named model/DTO/handler/contract type inside another type to avoid creating its own file. Organize related files in cohesive feature folders and preserve the approved layer boundaries.

**Legacy extract-when-touched rule:** Include any required extraction in the **user-approved plan** and shared-call-path regression assessment. When a new use case needs an existing type declared in a multi-type file, first extract **that type** into a matching dedicated file before changing or extending it. Do not silently keep adding functionality in the old grouped source file, copy the type into a second declaration, or rename/restructure its behavior merely to improve filing. Move only the types required by the authorized slice, plus unavoidable neighboring declarations needed to resolve file naming or compilation; leave unrelated legacy types for separately scoped cleanup. When extracting a file's namesake type, relocate/rename the remaining aggregate file as needed so its path no longer misrepresents what it contains. Report any remaining legacy multi-type files without treating them as newly compliant.

**Behavior-preserving extraction:** Preserve the existing namespace, declared type name, accessibility, public constructors/parameters, serialization shape, DI registration, EF mapping/table, AutoMapper configuration, route contract and business behavior unless the approved feature independently changes them. Update references/usings, retain copyright/comments on the relevant type, and run or provide appropriate compilation/regression checks. File moves are organizational changes, **not** reasons to introduce more entities, tables, interfaces, commands, domain models or state machines. Do not reorganize the entire codebase as a side effect of one feature.

**Partial and generated types:** A genuinely necessary `partial` type may occupy multiple explicitly named fragments, e.g. `ReservationRepository.cs` and `ReservationRepository.Bookings.cs`; each fragment file still declares only that same partial type, with no additional top-level types. Prefer consolidating fragments only when in scope and safe. Framework-generated source files are exempt; do not hand-edit generated files. If an established framework or generator requires a conflicting layout, surface that exception for approval rather than ignoring this rule.

**Illustrative migration:** If `BookingContracts.cs` currently contains `BookingView` plus other contracts, move the existing `BookingView` declaration to `BookingView.cs` before enhancing the history response. If a static `BookingContracts` helper currently lives in `BookingReviewHandlers.cs` and the current feature changes that helper, move the helper to its own `BookingContracts.cs` (resolving the existing filename collision through extraction/rename). Move involved query, validator and handler declarations into their own named files when they are touched; preserve their logic and namespaces.

**Review check:** For each new or modified `.cs` file, verify there is only one declared named type, the filename identifies it, and touched legacy types were actually extracted. Report any exceptions or remaining legacy grouped files explicitly.

### Validation and rule ownership

| Validation/rule | Example | Owner |
|---|---|---|
| Input validation | required resource ID, file size valid | FluentValidation/Application |
| Authorization/policy | Actor may modify this resource | Application |
| Business invariant | Completed operation cannot complete again | Domain |
| Persistence/concurrency guarantee | Two requests cannot complete the same operation concurrently | Persistence/DB |

A useful summary is:

> **Application orchestrates facts; Domain evaluates business truth; Persistence guarantees that the truth was not invalidated by concurrent storage changes.**

### External facts and transition placement

| Situation | Direction |
|---|---|
| State belongs to the same aggregate | Load aggregate → Domain transition → save |
| Rule depends on an external fact | Application retrieves fact → passes encapsulated fact/DTO to Domain |
| Cross-service fact | Application port → Infrastructure adapter → authoritative owner; HTTP for immediate results, approved Saga messages for asynchronous decisions |
| Domain entity needs DB/service itself | Avoid |
| Same transition rule is reused in multiple flows | Put the rule/state machine in the aggregate or Domain policy, not individual handlers |
| Race-sensitive state change | Domain validation + Persistence concurrency enforcement |
| Immediate authoritative answer required | Synchronous internal service API |
| Long-running/durable downstream reaction | RabbitMQ/MassTransit |
| UI wants realtime update | SignalR |
| Long-running multi-service transaction | Saga/process-manager pattern only when complexity justifies it |
| CORS origins | Configuration per environment, not hardcoded service code |

When a domain rule depends on information outside the aggregate, prefer passing a small named fact/value object/DTO into the Domain rather than passing a repository/service abstraction into the Domain.

### Environment-owned CORS and service endpoints

CORS allowed origins and service/frontend base URLs are environment configuration, not hard-coded business/service source. A development port such as `http://localhost:5173` must not become a permanent code assumption. Do not “fix” CORS globally with unrestricted origins when credentials or sensitive APIs are involved. Remember that CORS is a browser boundary; backend-to-backend HTTP and RabbitMQ communication are not governed by browser CORS.

## 3. Inputs, mapping and validation

The DTO/mapping and ASP.NET conventions below apply where those mechanisms exist. For file/CLI/library input, apply equivalent schema/format validation, explicit missing/null semantics, safe parsing and separation of untrusted input from protected state; do not introduce web-specific machinery.

Keep cohesive request/response DTOs and commands in Application. API maps client-controlled input to the use-case request. Separate request and command is an approved/useful pattern where the transport contract and use-case contract have distinct responsibilities; it is not a universal Clean Architecture law. Follow the established AutoMapper convention when the service/base API controller provides IMapper; prefer configured AutoMapper mappings over repetitive explicit request/response mapping and verify mapping configuration in tests. Keep maps narrow. Never map an unrestricted request onto a tracked security-bearing entity or let mapping decide authorization.

```csharp
// Application types; names/response shape must match the feature contract.
public sealed record UpdateOwnProfileRequest(string? FullName);
public sealed record UpdateOwnProfileCommand(string? FullName)
    : IRequest<OwnProfileResponse>;

// API action excerpt, inside an authenticated controller with the established Mapper:
var command = Mapper.Map<UpdateOwnProfileCommand>(body);
var result = await Mediator.Send(command, cancellationToken);
// Translate through the project's approved success/error response mechanism.
```

The own-profile example above illustrates two general rules: do not trust client-selected actor/owner identifiers as authorization authority, and do not use unrestricted `mapper.Map(body, trackedEntity)` writes that can overwrite protected fields. For an own-resource endpoint specifically, `body.UserId`/`body.AccountId` must not select who the caller is acting as. Neither `sealed` nor `init` is an authorization or validation boundary. Missing/null semantics must be explicit for partial updates.

For projects using the normal ASP.NET Core permissive JSON binding contract, ignore unknown JSON properties. Do not enable strict unmapped-member rejection (for example JsonUnmappedMemberHandling.Disallow) unless an approved endpoint contract explicitly requires it. Other input contracts (including contest JSON formats) may require different behavior; follow the authoritative schema. Ignoring unknown fields must not lead to mass assignment or assertions that unsupported writes succeeded.

JSON parsing/model-state errors occur before MediatR; handle them at API. Application validators enforce command rules; Domain maintains invariants. Use ValidateAsync with cancellation; serialize validator execution when shared scoped dependencies are not thread-safe. Keep writes out of input validators. Test actual DI dispatch, not only direct handler calls.

### Controller parameters: omit redundant `[FromBody]`

For JSON endpoints on an `[ApiController]` (including controllers that inherit the attribute), omit `[FromBody]` on an ordinary request DTO when binding-source inference is enabled and the DTO is not registered in DI. ASP.NET Core already reads that parameter from the request body. Name it `request`; its name does not determine how it binds.

```csharp
[HttpPatch("me")]
public async Task<IActionResult> Update(
    UpdateOwnProfileRequest request,
    CancellationToken cancellationToken)
{
    var command = mapper.Map<UpdateOwnProfileCommand>(request);
    var result = await mediator.Send(command, cancellationToken);
    return ApiResponseFactory.Success(result).ToActionResult();
}
```

Use an explicit binding attribute when omitting it would change the HTTP contract. For example, use `[FromQuery]` for a complex filter supplied in the query string, or `[FromBody]` for a scalar that must come from the JSON body. Leave `CancellationToken` unannotated; ASP.NET Core supplies it.

**Review check:** Before removing an existing `[FromBody]`, verify the controller or its base class has `[ApiController]`, the service has not disabled binding-source inference, and the parameter meets the DTO conditions above. Apply this convention to the action under review; avoid unrelated controller cleanup.

## 4. Trusted actor and per-operation authorization freshness

Apply this section only to projects with authentication/authorization requirements. Read the actual authorization ADR, operation classification matrix (if used), permission grants and revocation rules. Resolve identity, account/session/tenant/resource scope, token freshness and exception policies from those sources. Do not assume Account-based authorization or a TOKEN/REQUEST classification exists in every project. The detailed TOKEN/REQUEST and Saga profile below is retained for projects that explicitly adopt it; absent approval, use the existing security model and surface gaps rather than introducing a new distributed authorization architecture. For an offline solver with no actors, record this section as inapplicable; still enforce input trust boundaries and execution restrictions.

### Authentication and actor context

Where JWT-based ASP.NET Core authentication is approved, protected user APIs validate JWTs through framework authentication (signature/key, issuer, audience, allowed algorithm, lifetime/clock skew and required claims) and enforce `[Authorize]` or equivalent policy. Resolve access-token lifetime from the current security contract; do not assume a fixed lifetime. Controllers/handlers/Domain do not manually decode or revalidate JWTs. Public and machine/provider endpoints declare distinct trust policies.

Where the layered actor-adapter pattern is adopted, Application owns `ICurrentActor`; API implements it from authenticated `HttpContext.User`. Application does not depend on HttpContext, ClaimsPrincipal or ASP.NET types. Illustrative shape for a project with separate user and account identities:

```csharp
public interface ICurrentActor
{
    Guid? UserId { get; }
    Guid? AccountId { get; }
    string? RoleCode { get; }
    bool IsAuthenticated { get; }
}
```

Actual names/types must match the real token contract. Do not infer that `sub` is AccountId or `jti` is a GUID session key. Fail closed on missing/malformed required actor claims. In a token-time actor adapter, expose token-time identity only: no implicit account/session fetch, JWT validation, identity-service call or current-access authorization. Never trust body-selected actor IDs or spoofable headers. If user data is shared across Accounts, another active Account does not legitimize acting as the bound Account.

### Service-to-service authentication

Where service JWT authentication is approved, use a signed, short-lived service JWT in the `Authorization: Bearer` header for new internal HTTP capabilities. At API ingress, validate the signature against a trusted key, signing algorithm, issuer, sender identity, audience for the receiving service, lifetime, and permission for the specific capability. Bind the sender to authenticated JWT claims. A standalone sender or audience header carries no authentication authority. Keep machine identity separate from end-user identity and use protected transport outside explicitly configured local development. If a different approved mechanism is used, retain its equivalent security guarantees.

Illustrative asymmetric-key service integration: the calling service holds its own RSA private signing key; the receiving service receives the matching public key and restricts access to the approved dependency capability. Keep existing exceptions limited to approved endpoints. Changes to existing integrations need their own compatibility/migration plan. Read the actual service authentication contract.

**Separate design gate:** Pairwise service keys or additional encryption for service traffic, including possible broker payload encryption, require separate approval covering key distribution, rotation and recovery. JWT signing authenticates the sender and protects token integrity. TLS protects HTTP traffic in transit.

### Public signing keys and startup order (JWT/JWKS profile)

**Verify current implementation first:** An identity provider may issue RS256 access tokens and publish public verification keys at `GET /.well-known/jwks.json` (or configured path). Only the issuer receives the private signing key. Inspect each consumer's actual middleware and configuration; populated public-trust settings, development authentication handlers and healthy containers do **not** prove JWKS-backed JWT authentication. Identify missing consumer middleware as a distinct task, not an implemented capability.

Consumers obtain **public verification keys**, never the signing private key:

| Consumer configuration | Local host process | Docker application network |
| --- | --- | --- |
| `JwtValidation:Issuer` | `<approved issuer>` | Same configured issuer |
| `JwtValidation:Audience` | `<approved audience>` | Same configured audience |
| `JwtValidation:JwksUri` | `http://localhost:<host-port>/.well-known/jwks.json` | `http://identity-service:<internal-port>/.well-known/jwks.json` |

These are illustrative configuration names and URL patterns, not defaults. Preserve environment overrides and configured JWKS path. Docker uses service DNS and internal ports, not host localhost (which would refer to the consumer container itself). Host runners supply the corresponding host URI. A public JWKS endpoint normally needs neither a bearer token nor a service key; confirm the actual contract.

The response is the standard `{"keys":[...]}` document. For an RS256 profile each active RSA JWK has `kid`, `kty=RSA`, `use=sig`, `alg=RS256`, `n` and `e` as applicable. Match the JWT header's `kid` to a trusted public key, then let authentication middleware validate signature, issuer, audience, allowed algorithm, expiration/not-before and required claims. A matching `kid` or decoded payload alone is not validation. Trust only the configured JWKS URL; never follow JWT-supplied `jku`/`x5u` locations. Use HTTPS/protected transport outside documented local development. Consult the current JWKS contract and version-matched framework JWT guidance.

A **JWKS endpoint is not an OpenID Connect discovery document**. Do not assign a bare JWKS JSON URL to `Authority`/OIDC `MetadataAddress` and assume discovery will work. Use an appropriate approved JWKS retriever/configuration manager integrated with authentication middleware, inward-owned configuration and Infrastructure transport. Controllers and Domain must not perform key downloads or custom JWT validation.

**Startup/concurrency requirements when implementing this profile:**

- Starting a consumer must not require a successful network request to identity service. Avoid synchronous key downloads in constructors, DI factories or host startup. A background warm-up must handle DNS failures, refused connections, timeouts and non-success responses without terminating the host.
- Without a usable trusted key, protected requests fail closed with the approved authentication/dependency error contract. Never accept an unverified token, generate a replacement key, or fall back to a shared signing secret. Keep process liveness separate from authentication readiness; a key-service outage should not produce a restart loop.
- Cache public keys and validate locally. Inspect the publisher's cache headers and approved key-rotation policy. Bound cache freshness and any permitted stale-key grace explicitly; do not keep stale keys indefinitely or silently extend token expiration. Failed downloads must not replace a valid cached key set with an empty set.
- Coordinate concurrent refreshes so many requests/unknown `kid` values do not each launch a download. Use a shared in-flight refresh per configured issuer, bounded timeout, retry backoff/jitter and throttling for unknown-key refreshes. Publish a fully validated key-set snapshot atomically. Request cancellation must not corrupt the shared snapshot or leave a refresh lock held.
- Unknown `kid` remains untrusted until a bounded refresh obtains a matching valid key. Cached trusted keys may be used only within the approved cache policy. Recovery must work after identity service becomes available, without restarting consumers. Specify timeout/backoff/cache-grace values and error-envelope details in the consumer task before implementing them; this section does not claim a cache/refetch implementation already exists.
- Keep key discovery separate from per-request Account/session freshness and REQUEST Sagas. Public-key caching is not an authorization-state cache and does not change the approved TOKEN/REQUEST rules below.

Consumer tests must cover cold start with the identity service unavailable; eventual recovery; warm-cache outage; simultaneous cold/unknown-key requests; malformed/empty JWKS; an unknown key that remains unknown; wrong algorithm/issuer/audience/signature; key-set replacement; and continued process liveness. Verify single-key versus overlapping rotation from the actual contract; do not assume rotation support.

**Startup checks and limits:** Inspect any existing startup test. A useful controlled check starts compiled consumers with an unavailable identity-service endpoint and isolated dummy database settings (only where safe), verifies the approved liveness endpoint, and asserts no prohibited startup request to the identity service. Record the actual build and test commands. This proves startup behavior at that revision; it does not prove authentication or business operations work during an outage.

If schema and application Compose files are separate projects, an external Docker network supplies connectivity, not dependency ordering. Complete approved schema initialization/migration before starting app services; where supported, use `compose up -d --wait` for infrastructure health, then apply approved migrations. For initialized environments, wait for infrastructure health before the app runner. Simultaneous starts do not guarantee database readiness; development seeding may require the database. Do not claim a JWT change fixes every startup race. Within a single Compose model, `depends_on: condition: service_healthy` can gate a dependency, but does not replace recovery when it later goes down ([Docker startup-order documentation](https://docs.docker.com/compose/how-tos/startup-order/)).

### TOKEN, REQUEST and non-user origins (conditional authorization profile)

Use these named modes only when the project explicitly approves them. If an existing profile differs, follow the approved contract and request approval for any change. Do not weaken project-specific freshness requirements.

- `TOKEN` is the default only where the approved classification matrix says so. Enforce endpoint policy, local ownership/scope and Domain invariants; do not contact the identity service solely to refresh claims when token-time authority is explicitly accepted. Remaining token-lifetime staleness must be approved.
- The approved matrix selects the `REQUEST` operation families. The HTTP handler atomically persists pending workflow intent plus outbox and returns accepted/pending, never a premature final success. Under this profile it does not synchronously query the identity service for freshness.
- A durable Saga obtains Account-current authority asynchronously. Only explicitly approved independent reversible/speculative steps may overlap that check. Persist each branch outcome and cancellation intent; join the current correlated outcomes. Accepted `Allowed` and all required prerequisites gate finalization/irreversible protected effects. Denial with in-flight/unknown work requires reconciliation or compensation before clean cancellation is reported.
- The identity authority evaluates current user/account/role authority, not a token-role echo. The resource owner still decides ownership, tenant/resource scope and business truth. Account-current does not guarantee exact browser-session continuity after admission; under this profile JWT expiry or session-only revocation does not automatically cancel the Saga. Follow the approved revocation semantics.
- Identity-service-owned login/refresh/security workflows use authoritative local checks, concurrency and audit without an authorization Saga merely for local data. Existing local security/factor versions do not imply a distributed AccessVersion mechanism.
- Internal consumers, devices and external providers use service/device/provider trust; do not fabricate an end-user actor. Agent/chatbot actions inherit the underlying action's freshness and user-confirmation requirement. Preserve explicitly approved safety/obligation exceptions (for example, an account lock must not strand a person where a physical exit obligation applies).

Current-access integration uses inward-owned semantic contracts. Illustrative `ICurrentAccountAccessRequester.RequestAsync(CurrentAccountAccessRequest, CancellationToken)` dispatches/records a request, not a grant. Include workflow/correlation ID, authorization attempt identity/number, trusted actor snapshot and approved policy context; exact wire fields remain a use-case contract. Infrastructure owns approved broker/scheduling adapters. Never persist raw JWT/refresh/password/MFA credentials in workflows, messages, domain records or logs.

Do not introduce `IAuthorizationRequirement`, `IRequiresAuthenticatedActor`, `IRequiresCurrentAccess`, an executable `AuthorizationFreshness` enum or a generic authorization-dispatch pipeline merely because this profile exists. Classification is a reviewed design contract, not automatic runtime enforcement. No freshness attribute, property, registry entry or equivalent declaration is required unless explicitly approved. Follow the matrix and implement/test corresponding behavior directly. Additional `COMMIT`/`WORKFLOW` modes, AccessHandle and AccessVersion require separate design approval.

### Saga reliability and design gates

Use the approved numeric retry/redelivery/timeout and unknown-outcome policies from the current ADR; document justified overrides and tests. Do not multiply middleware redelivery with Saga reissue schedules. New current-access evaluations get new authorization attempt IDs; retries of the same business effect reuse its stable operation ID. Fence stale-attempt ALLOW, duplicates, expired commands and terminal-state resurrection. Authorization unavailability is distinct from denial; an unknown effect is distinct from failure. Reconcile by the owner's authoritative evidence; `NotFound` alone does not prove no effect. Compensation has its own stable identity referencing the original effect.

Every important Saga must specify permitted speculative effects and limits, separate branch state/join, authorization gate, actor/policy contract, retry owner and total budget, deadlines, idempotency/retention, status reconciliation, denial with late/in-flight effects, accepted post-ALLOW race, revocation by state, pivot, compensation, forward recovery and manual-review/observability behavior. Missing material details are unfinished design: surface that boundary and continue independent work. No global capacity-hold policy or timestamp cleanup is implied. Preserve historical, physical and financial facts.

Where approved, SignalR (or equivalent realtime transport) is best-effort revocation UX after backend security commit. Backend targets affected connections; client clears credentials/state/caches, stops reconnect and returns to Sign In without normal logout against an already revoked session. Missing delivery does not enforce freshness; scale-out requires a separate approved design if needed. Follow the current revocation contract.

## 5. Tracked writes, UoW and atomic authorization

Apply the EF Core specifics when using EF Core; otherwise enforce equivalent transaction, freshness, concurrency and narrow-write guarantees in the installed persistence mechanism. For purely in-memory/algorithmic state, apply the same reasoning to shared mutable state, ownership, rollback, synchronization and atomic publication; do not add a database.

Load a tracking entity in the intended scoped context, apply a narrow domain mutation, then save through the UoW. Do not call DbSet.Update merely to save one changed field. A no-tracking object will not persist by mutation alone; use a deliberate attached/targeted update design if chosen.

```csharp
// Only after authoritative access has been guarded:
user.ChangeFullName(approvedName);
await unitOfWork.SaveChangesAsync(ct);
// Avoid: repository.Update(user); // broad stale-field writes
```

Ordinary single-SaveChanges operations do not need explicit transaction management or resource locking solely to repeat EF Core's guarantees when the operation is simple and correctness does not depend on serializing against competing writers. Use the lightest mechanism that preserves the approved business meaning.

Use this decision rule:

```text
Simple state change
+ no scarce/shared invariant
+ concurrency outcome is acceptable
        ↓
SaveChangesAsync
No manual transaction/lock

Check-then-claim scarce/shared resource
or financial/security invariant
or duplicate state would be invalid
        ↓
Deliberate concurrency protection
+ real concurrency tests
```

For example, a normal own-profile name change may load the authorized target, apply the narrow mutation and call SaveChangesAsync. Last-write-wins between concurrent name edits is acceptable unless the feature contract says otherwise. A concurrent Account status/permission writer taking a lock does not automatically protect a name update unless both operations participate in the same locking/concurrency protocol or contend on the same database row; do not claim implicit coordination.

Escalate to explicit transactions, row/advisory locks, optimistic concurrency, database constraints, or another deliberate concurrency mechanism when a stale check can violate a business invariant. Typical examples include claiming/reserving the same slot for an overlapping time, consuming limited capacity, creating duplicate active sessions, settlement/financial state transitions, or security-sensitive operations whose contract requires revocation/permission changes to serialize with the write.

Prefer database uniqueness/exclusion constraints and atomic conditional updates where they can enforce the invariant directly. When serialization is required, identify every competing writer, define a consistent locking/concurrency protocol, use fresh authoritative state inside a short transaction, and test real conflicting orders. A SELECT predicate or isolated lock that competing writers do not share is not proof of atomicity.

Avoid a split "check then mutate elsewhere" pattern such as:

```csharp
if (!await repository.IsActive(sessionId, ct))
    ...

await repository.Complete(sessionId, ct);
```

unless there is a specific approved reason. That shape typically performs a status read and a later state update with a race window between them.

Prefer loading the aggregate, invoking the business transition, and then persisting it:

```csharp
var session = await repository.GetByIdAsync(id, ct);

session.Complete();

await unitOfWork.SaveChangesAsync(ct);
```

Protect the actual write with optimistic concurrency, a conditional update, a database constraint, row/advisory locking, or another deliberate mechanism **only when the invariant requires it**.

For processes with many meaningful state transitions, centralize the state machine in the aggregate or a reusable Domain policy rather than scattering transition checks across controllers, handlers, repositories and consumers. Keep transport/retry state outside that business state machine unless it is itself a business concept.

Tracking queries can reuse stale entities without overwriting scalar values. A FOR UPDATE query acquires a lock but need not refresh the EF identity map. Use authoritative projections/reloads when a guarded flow requires fresh state; do not clear a context containing unrelated pending work. Do not hold DB locks during external calls. Bound retries and distinguish known rollbacks from unknown commit outcomes; never blindly repeat external effects.

## 6. Frontend responsiveness and shared UI implementation rules

Frontend work must remain responsive on mobile even when the current MVP is primarily web. Use the existing design system and responsive primitives; do not create a separate mobile-only product unless a later approved requirement asks for one.

Shared implementation requirements:

- support desktop, tablet and mobile layouts without horizontal page overflow;
- grids/cards/tables must collapse, wrap, stack or provide an intentional responsive alternative instead of becoming unreadable;
- keep primary actions reachable and touch-friendly on smaller screens;
- preserve information hierarchy when content is condensed; do not hide authoritative status/critical actions merely to fit a breakpoint;
- use existing spacing, typography, component and breakpoint conventions before inventing a parallel responsive system;
- keep feature-specific layout/content requirements in the applicable product/task/FE documentation rather than promoting them into this global coding guide.

The shared coding guide defines **responsive implementation quality**, not the exact layout or language of individual project pages.

### Event-driven updates and polling approval gate

Prefer approved backend SignalR events (or equivalent realtime notifications) for frontend updates where those events are available. Fetch an initial authoritative snapshot and reconcile after reconnecting; coalesce event bursts and refresh only affected resources rather than repeatedly reloading the whole screen.

**Prioritize approved event-driven notifications and closing backend event-contract gaps over making the frontend poll resources.** If required support is missing, incomplete or unclear, prepare a backend handoff with explicit requirements and proposed contract before choosing polling. Identify owner, committed changes that trigger notifications, event names and payload/resource identifiers, authorized recipient scope, and snapshot/reconnect reconciliation. Distinguish proposals from implemented capabilities; do not invent support or modify backend outside scope. Request backend work/contract clarification and continue independent frontend work. Any polling still required must pass the approval gate below.

**Polling is a last resort, including fallback polling during a disconnected realtime connection. Before implementing new polling or expanding existing polling, explicitly explain why event-driven updates cannot satisfy the requirement and obtain the project owner's explicit approval.** "Owner" here means the project owner/requesting decision-maker, not the application's Owner role. A missing backend event or a connection failure is a reason to propose polling, not automatic permission to implement it.

The proposal must identify the affected endpoints, trigger/start conditions, interval, expected requests per active client and scaling impact, stop conditions, and safeguards against overlapping requests, duplicate timers and unbounded retries. Record the reason and approval in the task's existing decision record. Without approval, leave the polling proposal pending and continue independent work; do not silently introduce a timer-based fallback. Existing polling is not retroactively approved by this rule: identify it during relevant reviews and seek approval before expanding it.

## 7. Uniform errors and practical OCP

Use the project's approved error and logging contract. The following framework-specific guidance applies to compatible ASP.NET Core projects; other applications must provide equivalent stable, safe error reporting, correct exit/status semantics and cancellation handling.

Use the **built-in ASP.NET Core exception-handling middleware** via `UseExceptionHandler(...)` together with DI-registered `IExceptionHandler` implementations (`AddExceptionHandler<T>()`). `IExceptionHandler` is the framework-supported handling strategy invoked by the exception-handler middleware; it does **not** remove middleware from the request pipeline.

For compatible ASP.NET Core projects adopting this direction, do not maintain a parallel custom catch-all `ExceptionHandlingMiddleware` duplicating the framework mechanism unless an approved requirement demonstrates a need the built-in pipeline cannot satisfy. Verify the installed .NET version. Preserve extensible exception classification and translation without making one custom middleware own every exception rule.

Use API-owned `IExceptionHandler` integration, dictionary-based known-exception mapping and safe fallback. Keep core response-writing stable as mappings are extended. Small central registration is acceptable; introduce feature mapping providers when they earn their complexity. Do not require one class per exception.

For projects using this public error-envelope convention, the fields are `success`, `code`, `message`, `errors`, and `traceId` as applicable. Actual HTTP status belongs to the response status and is **not duplicated in the JSON body**. If the project has an approved different wire format, do not silently change it.

```csharp
// Internal API translation model; never serialize this whole object.
public sealed record ErrorHandlingResult(int HttpStatusCode, ErrorMessage Error);
// Lookup mechanism and result shape serve different purposes:
IReadOnlyDictionary<Type, Func<Exception, ErrorHandlingResult>> mappings;
// Write actual HTTP status; serialize only the approved public envelope.
```

Use stable readable public codes such as VEHICLE_TYPE_INVALID. Keep public messages safe and intentional. FE branches on code, not English wording. Omit duplicated HTTP status from JSON; still set the correct actual HTTP status. Do not return HTTP 200 for an unsuccessful Result.

Define exact-type/base-type matching explicitly; duplicate registration fails early; fallback is deterministic. Keep status/message together rather than divergent switches. Immutable singleton registries/handlers must not capture scoped DbContext/services. Exact dictionary matching does not automatically handle subclasses. Do not justify dictionary choice with unmeasured claims that it is always faster than conditionals.

Register known handling before safe unexpected-error fallback. Unknown exceptions produce sanitized 500, never arbitrary exception.Message/Source/stack/SQL. Known DB conflicts may have deliberate mappings; generic database failures are not automatically HTTP 400. Avoid overlapping catch-all systems.

Integrate non-exception producers separately through shared error formatting: MVC binding/validation, JWT challenge/forbid, applicable route/client/status errors such as 404/405/415/429. Preserve WWW-Authenticate: Bearer. Adopting IExceptionHandler does not automatically cover those responses or authorize changing the envelope to ProblemDetails.

Once Response.HasStarted, propagate failure appropriately; do not swallow it or append another JSON envelope. Keep HEAD and 204 bodyless, and binary/streaming success responses intact. Distinguish client cancellation from unexpected failures. Configure version-specific handled-exception diagnostics deliberately and assign one unexpected-error logging owner.

## 8. Logging and asynchronous integration

Apply the RabbitMQ/MassTransit, transactional outbox and Quartz.NET details below when those mechanisms are approved and installed. For other stacks preserve the same authority, durability, idempotency, recovery and verification guarantees through their approved equivalents. Do not introduce these mechanisms into a project that has no such requirement.

Use the established structured logging framework (for .NET, Microsoft `ILogger<T>` with providers); do not implement an unnecessary custom logger or route routine diagnostics through business messaging. Request/process completion logging records safe metadata, duration/status and correlation. Do not log passwords, tokens, OTPs, raw request bodies, PII, or other sensitive user-provided data by default. Redact/structure sensitive identifiers according to the applicable security/audit contract. Separate operational logs from business audit records.

### Service integration decision rule

Use **synchronous internal service APIs** when the approved interaction requires an immediate authoritative response. Under the optional `REQUEST` freshness profile, durable asynchronous admission and Saga coordination are intentional, not an immediate HTTP dependency.

Use **the approved durable messaging mechanism** (RabbitMQ/MassTransit in this reference profile) for durable facts, asynchronous commands, downstream reactions and eventually consistent integration.

Do not use publish/subscribe merely as blocking RPC in disguise. Approved asynchronous current-access requests and correlated Saga outcomes are intentional durable workflows.

A business dependency does not automatically require a synchronous network dependency. For example, fulfillment may depend on successful payment without keeping an HTTP request open while waiting for confirmation.

Use HTTP when the caller needs the authoritative result now to continue the current request, for example:

- obtain a required immediate recognition or computation result;
- find/validate the current authoritative resource or session;
- calculate authoritative price;
- create/retrieve a payment intent.

Use a RabbitMQ integration event when a durable business fact has already occurred and other services need to react eventually and reliably, for example:

- `PaymentSucceeded`;
- `ResourceReservationExpired`;
- `ResourceAllocated`;
- `CheckoutCompleted`;
- `RefundCompleted`.

Prefer fact-style integration events for downstream reactions. Do not publish a cross-service command merely to tell another bounded context exactly how to mutate its owned aggregate unless an explicitly approved asynchronous command contract requires that behavior.

SignalR is for realtime client notification, not durable backend integration and not proof that the business transaction committed.

### Event-driven execution and durable deadlines — preferred direction

For a known business trigger, **react to the committed fact or command** rather than repeatedly scanning all business rows on a short timer. Examples: committed hold → order-provisioning intent; verified deposit → reservation confirmation; dependency ready → resume the corresponding command. Use existing MassTransit/RabbitMQ plus transactional outbox/inbox and idempotent Application handlers where their contracts support the need. Do not simulate responsiveness by polling another service's payment status during an open request.

For a deadline such as hold expiry H, prefer **one durable scheduled command at the authoritative deadline**, if the installed infrastructure actually supports durable delayed delivery. Its handler must lock/reload current state and evaluate authoritative database time and business guards; an event becoming due is not itself proof the hold must expire. Duplicate, early, late or reordered delivery must be safe. A delayed/missed expiry notification cannot extend an expired hold: other capacity writers must still evaluate the stored deadline when deciding conflicts.

**Use Quartz.NET when a job scheduler is needed and the project approves the .NET scheduling profile.** Otherwise propose the existing approved durable scheduler or a justified alternative. Before replacing a polling worker, trace responsibilities and verify what existing broker messages, transactional outbox and owner recovery paths already cover. Retire redundant work and close missed event handoffs at the owning transaction. Bring a new scheduler forward for separate plan approval only when a required deadline or time-based recovery has no proven durable trigger. Keep integration in Infrastructure and dispatch to existing Application commands or approved messaging endpoints. For restart-safe jobs, use a persistent job store and stable job/trigger identities. Define missed-trigger behavior and verify failover for intended deployment topology. Keep business deadlines and idempotency checks in the owning service.

**Verify the scheduling setup before implementing.** Check compatibility with the installed .NET and MassTransit versions, schema provisioning, message delivery, and restart and rollback behavior. Prove recovery across the business commit, Quartz trigger registration, and command execution or handoff. A timer, process-local `Task.Delay`, or an in-memory job store can lose scheduled work on restart. Package selection, schema changes, hosting and rollout still require the existing plan approval.

Background services are **not banned**: broker consumers, outbox delivery, required authorization/dependency coordination, startup repair and bounded reconciliation may legitimately run in the background. Avoid *frequent normal-path business-table polling by default*, not background processing itself. Use an indexed due-work scan or periodic repair only when its correctness, recovery requirement and cost are justified and approved; do not replace or remove unrelated existing workers during a feature refactor.

Document trigger ownership, transaction/outbox boundary, stable identity, retry owner/budget, failure-to-publish behavior, restart recovery, consumer idempotency, and authority for deadline/state decisions. If an event-driven scheduler is not available under current infrastructure, **report the blocker and propose a separate slice** rather than silently substituting an unsafe timer or installing new infrastructure. Do not assume broker delivery is exactly-once even when the upstream producer emits one logical event.

### Messaging implementation boundary

Define inward-owned integration ports (such as Application `IEventPublisher`) and implement them in approved Infrastructure adapters. Verify installed versions and scoped dependencies. Keep Domain independent of transport packages. Use approved event ownership, schema/version, identifiers, intended consumers and minimal payload. Do not invent downstream uses. Audit identity must distinguish acting identity from affected subject/account where applicable. Resolve no-op event semantics explicitly.

When a business state change and its integration event must not diverge, use the framework-supported transactional Bus Outbox with the **same owning DbContext** so the business mutation and outbox rows commit atomically. A single `SaveChangesAsync` does not need an extra manual transaction solely for the outbox; introduce an explicit transaction only when the use case spans multiple saves/database steps that must commit as one unit. Do not substitute direct publication, an in-memory buffer or a bespoke relay without a new decision.

The following **profile mutation is only an illustrative example** of the general atomic-outbox rule; it does not make profile publication mandatory for unrelated features:

```csharp
// Illustrative ordering: publisher is scoped and configured for the EF Bus Outbox.
user.ChangeFullName(name);
await publisher.PublishAsync(approvedEvent, ct); // captured by the configured Bus Outbox
await work.SaveChangesAsync(ct);                 // business change + outbox rows commit together
// Background delivery later publishes to RabbitMQ.
```

The example requires verified outbox integration; it is unsafe with a direct broker publisher. When a feature contract requires an event, API success means the required business change and outbox capture are durably recorded; it does **not** mean downstream consumers have finished.

Producer and consumer delivery may be implemented/deployed separately only when the approved rollout explicitly allows it. Before enabling delivery, make sure the required durable topology/consumer ownership is defined, or use an explicitly supported mode that retains outbox capture while delivery is intentionally disabled. Broker acceptance alone does not guarantee storage for subscribers that did not have the necessary durable topology. Define topology ownership, retention, cleanup, pending-backlog monitoring and retry/error behavior. No expiry/overflow policy may silently contradict required delivery.

Expect duplicate delivery; future consumers need idempotency and atomic processing/deduplication appropriate to their store. Do not promise end-to-end exactly-once. Outbox state is not a permanent audit log. RabbitMQ durability is not event sourcing, and no event-replay system is implied.

## 9. Schema and rollout constraints

Apply when the project uses persistent schema/migrations or distributed deployment; for CLI/library projects, preserve file-format, API/ABI, packaging and output compatibility as required. No schema or deployment changes are implied.

Inspect existing EF mappings/migrations/SQL scripts before proposing tables. Use installed MassTransit mappings for compatible outbox entities and indexes; distinguish required producer and consumer state. Do not create overlapping custom tables.

Generate a reviewable database migration/script (PostgreSQL SQL where applicable) and explain tables/indexes, cleanup, permissions, deployment order and risky rollback. Keep migration/model snapshot consistent where applicable. Never auto-apply to existing/shared DB or enable startup migrations under the current approval. Disposable verified isolated test DBs are separate from user schema deployment.

When a feature's correctness depends on the transactional outbox, missing required outbox schema means that feature is not deployment-ready. Never hide missing schema with direct publishing, dropped events or fake success. Distinguish code completion from deployment readiness.

## 10. Verification and handoff

Review behavior, not merely coverage percentages. **First confirm the implemented changes match the plan explicitly approved by the user**, including authorized deviations and risk controls. Execute focused new-behavior tests **and regression tests for affected existing call paths**; do not repeat broad testing without a concrete reason. Report actual commands/outcomes, baseline differences, failures, skips and environment limitations. Preserve accepted historical results with revision/configuration/fixture provenance; never present them as fresh execution. Reuse unchanged evidence when still applicable; retest changes and affected dependencies, then run the approved phase-completion suite. Resume from the last accepted checkpoint rather than restarting.

Use the lightest verification level that can actually prove the behavior. Respect an explicit user instruction to leave smoke, integration, automated-test execution or Postman/manual runs to the user: still author appropriate tests and give exact commands/UI steps, but mark them **NOT RUN — USER VERIFICATION REQUIRED** instead of executing them or claiming a pass. Lightweight build/static checks remain optional within the user's permitted scope.

For RabbitMQ/MassTransit work, prefer in this order as appropriate:

1. unit tests for pure Domain/Application behavior;
2. integration tests for outbox, consumer idempotency, database concurrency and adapter behavior;
3. API tests for exposed contracts;
4. targeted manual cross-service verification when it is materially quicker and the remaining risk is understood.

For local broker-backed verification, prefer reusing one development broker/container across many tests rather than starting a broker per function/test method:

```text
docker compose up rabbitmq
        ↓
many tests reuse it
```

A real RabbitMQ integration test is required when the claim depends on broker topology, routing, retry/redelivery, durability, or outbox recovery. An in-memory bus test does not prove those properties.

Select verification categories according to the behavior changed; do not mechanically run irrelevant suites:

- HTTP success plus applicable binding/type/content errors; correct status/envelope; challenge/forbid headers; 404/405/415/429 or other framework producers when relevant.
- Authorization for every affected role/scope, including TOKEN/REQUEST if selected by the approved matrix, identity-owner local security checks, own-resource/tenant/resource boundaries, accepted stale/revocation windows and service identity. For REQUEST test either branch order, denial during in-flight work, late success, stale authorization attempts, unknown outcomes, deadlines and restart recovery; no speculative step without its own approval.
- Input and Domain boundary cases, including unknown JSON fields being ignored without mutating protected/unsupported fields.
- Concurrency tests proportional to the actual invariant: simple accepted last-write-wins updates do not require lock/race harnesses solely for ceremony; flows that depend on serialization require real PostgreSQL conflicting interleavings, fresh-state verification and every participating writer/protocol.
- When messaging/outbox is in scope: business/outbox atomicity, no event after rollback, stable event identity across delivery retries, duplicate/redelivery safety, broker outage/recovery, durable routing/topology and consumer idempotency as applicable.
- Error-path behavior including response-started failures, HEAD/204/stream success, cancellation and redacted/nonduplicated logs when affected.
- Frontend responsiveness across representative desktop/tablet/mobile widths when UI code changes.
- For algorithms/optimization: independently derived expected results and counterexamples; boundary, precision, malformed input, degeneracy, cancellation, rollback/checkpoint preservation, deterministic or seeded reproduction, and resource stress where relevant. Test original input/output contracts and the actual serialized bytes. Distinguish proof/certified bounds from heuristic failures and estimates. Use the authoritative checker/oracle for acceptance; local checkers are provisional when they disagree or their authority is unknown. Visualization, approximate representations and browser calculations are diagnostics only; never let them mutate original outputs or certify correctness.
- For benchmark-driven projects: freeze a reproducible baseline with revision, binary/build, configuration, seed, fixture manifest/hashes and raw measurements. Compare matched workloads, hardware/concurrency, measurement boundaries and equal budgets where needed. Separate correctness from objective quality and runtime; preserve the official priority order and full penalties for failures/timeouts. Measure relevant whole-process limits including startup/output and shutdown, and reserve a safety buffer. Report per-case and aggregate metrics, uncertainty, failure cases and profiling evidence. Keep development tuning separate from independent evaluation. Do not hardcode input identities or exploit checker discrepancies. Respect offline, allowed-dependency and other contest/evaluation restrictions. Do not claim an improvement from estimated metrics or from a changed benchmark configuration without disclosure.

Mocked locks/transactions do not prove database concurrency. In-memory bus tests do not prove real RabbitMQ durability. A missing environment is a disclosed validation gap, not a pass. Use production-like DI to verify behaviors/adapters are actually registered.

Deliver the **approved-plan reference and scope**, actual files changed, end-to-end call/data path, existing-call-path impact matrix (with before/after evidence), decisions versus proposals, setup/migration instructions where applicable, tests and residual risks. Explicitly report deviations, unresolved assumptions, remaining flaws and regression tests **NOT RUN**, with owners and reproduction steps. For PR review, lead with concrete defects and file/symbol evidence; distinguish requirements violations from style preferences. For coding tasks, report each completed slice, what was **not** implemented, its dependency/owner, and any exceptional-case next-slice proposal requiring approval. Include suggested Conventional Commit text without committing unless authorized. Checkpoint phases in the established task/session document to support resumption. For experimental projects, include measured baseline/candidate deltas and a go/no-go recommendation without declaring untested methods ineffective.

## 11. Quick rejection checklist for agent-generated changes

- Reject **any code, test, contract, schema, config or other project-file implementation change applied before the user reviewed and explicitly approved its concrete plan**, even when the product direction was previously approved. Reject silent expansion beyond the approved plan and material deviations without reapproval.
- Reject plans that provide only a list of edits without source-backed rationale, explicitly verified/unverified assumptions, plausible flaws/risks, alternatives, affected existing call paths, a regression impact matrix and a verification strategy the user can understand and challenge.
- Reject claims that a shared refactor is safe based only on a build or new-feature tests when previously working call paths were not inspected and regression-tested or clearly marked unverified.
- Reject deletion of legacy code, tables, consumers or workers without verified remaining dependencies, historical-data/rollout obligations, compatible replacements and explicit retirement criteria.
- Reject new or materially modified C# files declaring multiple named types, grouped contracts/handlers that were extended instead of extracting the touched legacy type, and file moves that silently change namespace, public contracts, business behavior or EF mapping.
- Reject client-selected actor/owner identifiers used as authorization authority for own-resource operations, and authorization that ignores authenticated/current identity, account/session/tenant/scope required by contract.
- For an approved TOKEN/REQUEST profile, reject blanket current-access network checks for TOKEN, synchronous REQUEST admission, unapproved speculation and finalization before Allowed. In any identity/workflow design reject fabricated actors, raw JWT persistence, unbounded retries and unknown-as-failed cleanup.
- Reject transactions/locks added without an identified concurrency invariant, and reject atomic-authorization claims when competing writers are not coordinated through the same protocol and fresh state.
- Reject broad tracked-entity Update or request-to-entity mapping that can overwrite security fields.
- Reject unapproved client-controlled references, ownership claims, media/security-field mutations, or invented read conversions that are not supported by the authoritative contract.
- Reject strict unknown-JSON rejection against an approved permissive endpoint contract; reject ISender substitution against an approved IMediator convention; reject duplicated HTTP status in the public body when the approved envelope excludes it.
- Reject safe-error claims that miss framework response producers, swallow started-response exceptions or expose unknown messages.
- For the approved ASP.NET error-handling profile, reject a new custom catch-all middleware duplicating `UseExceptionHandler` + `IExceptionHandler` without explicit architecture approval.
- Reject direct broker publication presented as atomic outbox, silent unrouted events or claims that a future consumer receives historical publications automatically.
- Reject RabbitMQ/pub-sub used as synchronous RPC in disguise when an immediate authoritative service API is the approved fit.
- Reject Domain code that fetches repositories/services instead of receiving already-resolved facts from Application.
- Reject repeated business-state transition logic scattered across handlers/repositories/consumers when a shared aggregate/domain state machine should own it.
- Reject FE code that treats SignalR or client-calculated financial values as authoritative business state.
- Reject hardcoded CORS origins/service URLs that belong to environment configuration.
- Reject new cross-service/architecture direction implemented without the architecture approval gate when the guide/approved contracts do not already decide it.
- Reject speculative exceptional-case state machines, receipt tables, coordinators or retries added before verifying that the scenario is reachable and whether its authoritative service already owns the guarantee; require a justified, approved follow-up slice.
- Reject repeated short-interval business-table polling presented as the default event-driven workflow when a supported durable trigger exists; also reject in-memory-only deadline timers or unapproved scheduler plugins masquerading as durable scheduling.
- Reject implementations that expand through all hypothetical future slices without a checkpoint, duplicate an upstream service's financial/business ownership, or use SOLID as a pretext for needless abstractions.
- Reject scripts auto-applied to the user DB, guessed schema, fabricated test passes, or concealed pending contract approvals.
- Reject algorithm claims based only on visualization, approximations, unverified local checkers, or mismatched benchmark conditions. Reject hardcoded test recognition, invalid output, unapproved objective/constraint changes, unsafe deadline handling, or replacing a validated incumbent with a worse/unverified result. Reject deletion of a frozen comparison baseline required by the approved research plan.
- Reject importing stack-specific conventions, stale task IDs, fixed environment values or invented service owners into unrelated projects; identify and justify applicable versus inapplicable checks.

## 12. Reference entry points

Use version-matched official sources when implementation details are uncertain:

- ASP.NET Core error handling (select the installed framework version): https://learn.microsoft.com/en-us/aspnet/core/fundamentals/error-handling
- EF tracking behavior: https://learn.microsoft.com/en-us/ef/core/querying/tracking
- PostgreSQL locks: https://www.postgresql.org/docs/current/explicit-locking.html
- MassTransit outbox: https://masstransit.io/documentation/patterns/transactional-outbox
- Quartz.NET documentation: https://www.quartz-scheduler.net/documentation/
- .NET integration-event architecture: https://learn.microsoft.com/en-us/dotnet/architecture/microservices/architect-microservice-container-applications/asynchronous-message-based-communication

These references explain mechanisms, not project approvals. Resolve redirects and verify the installed version before copying API calls.
