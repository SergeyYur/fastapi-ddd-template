# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**asya-ms-template** — FastAPI microservice template based on Domain-Driven Design (DDD) with async support, CQRS pattern, Kafka messaging (Faststream), PostgreSQL, Dishka dependency injection, and structured logging (structlog).

**Stack:** Python 3.14+, FastAPI 0.124, SQLAlchemy 2.0, Pydantic 2.12, Faststream 0.6+, Dishka 1.7+, structlog 24.4+

## Commands

```bash
# Install dependencies
uv sync
uv sync --all-groups  # with dev deps

# Run application
python -m src.presentation.api
uvicorn src.presentation.api:create_app --factory --reload --host 0.0.0.0 --port 8000

# Database migrations
alembic revision --autogenerate -m "description"
alembic upgrade head

# Code quality
uv run ruff check src
uv run ruff format src
uv run pyright

# Docker
docker-compose up -d  # PostgreSQL + Kafka
docker build -t fastapi-ddd-template .
```

## Architecture

Four-layer DDD architecture with clean separation of concerns:

```
src/
├── domain/                          # Pure business logic (no framework dependencies)
│   ├── common/
│   │   ├── entities/               # BaseEntity (abstract, with to_dict)
│   │   ├── events/                 # BaseEvent (frozen, UUID7, UTC timestamp)
│   │   ├── exceptions/             # BaseError, BaseDomainError, ValidationError
│   │   ├── interfaces/             # Abstract contracts (placeholder)
│   │   ├── repositories/           # BaseRepository[T] (abstract, async CRUD)
│   │   ├── services/               # BaseService (event recording/pulling)
│   │   └── value_objects/          # StringVO, IntegerVO, DateTimeVO, DateVO, TimeVO, BooleanVO, GenericValueObject
│   └── contexts/                   # Bounded contexts (domain models per context)
│
├── application/                     # Use cases (CQRS pattern)
│   ├── common/
│   │   ├── commands/               # BaseCommand, BaseCommandHandler[CT, CR]
│   │   ├── queries/                # BaseQuery, BaseQueryHandler[QT, QR]
│   │   ├── events/                 # BaseEventHandler[ET, ER]
│   │   ├── dto/                    # BaseDTO (frozen dataclass marker)
│   │   ├── exceptions/             # BaseApplicationError, RepoError, CommitError, RollbackError
│   │   └── interfaces/             # EventBus (Protocol), UnitOfWork (Protocol)
│   ├── contexts/                   # Command/query handlers per bounded context
│   └── utils/mediators/            # CommandMediator, QueryMediator, EventMediator
│
├── infrastructure/                  # Technical implementations
│   ├── config/                     # Pydantic settings (APP__, DATABASE__, KAFKA_BROKER__, LOG__, UVICORN__)
│   │   ├── settings.py             # Settings (env_file=".env", env_nested_delimiter="__")
│   │   └── particles/              # AppSettings, DatabaseSettings, KafkaBrokerSettings, LogSettings, UvicornSettings
│   ├── database/
│   │   ├── models/                 # SQLAlchemy ORM models (BaseModel with guid PK, naming_convention)
│   │   ├── mappers/                # BaseMapper (model_to_entity, entity_to_model)
│   │   ├── repositories/           # BaseSQLAlchemyRepository (abstract, async_session)
│   │   ├── readers/                # BaseSQLAlchemyReader (abstract, async_session)
│   │   ├── unit_of_work.py         # SQLAlchemyUnitOfWork (commit/rollback with error wrapping)
│   │   └── migrations/             # Alembic migrations
│   ├── messaging/
│   │   ├── broker/                 # KafkaMessageBroker, KafkaMessage (UUID7), KafkaMessageConsumer
│   │   ├── event_bus/              # KafkaEventBus (facade), IntegrationEventRegistry
│   │   │   ├── events/             # BaseIntegrationEvent (Pydantic dataclass, UUID7)
│   │   │   ├── handlers/           # BaseHandler[IET], IntegrationEventHandlerPublisher
│   │   │   └── transformers/       # BaseTransformer[ET, IET] (Domain -> Integration events)
│   │   └── topics.py               # INTEGRATION_EVENT_TOPIC constant
│   ├── log/                        # Structured logging (structlog + orjson)
│   │   ├── setup.py                # Logging configuration with library logger management
│   │   ├── processors.py           # add_callsite_info, add_process_info, add_thread_info
│   │   └── renderers.py            # ConsoleRenderer with ANSI colors
│   ├── http/                       # HttpClient (httpx AsyncClient wrapper)
│   ├── taskiq/                     # Async task queue (placeholder for future use)
│   └── ioc/                        # Dishka Dependency Injection
│       └── providers/              # DI providers (Settings, Database, Mediators, EventBus, MessageBroker)
│
└── presentation/                    # API Layer
    └── api/
        ├── __init__.py             # create_app() factory with lifespan, Kafka router setup
        ├── __main__.py             # Uvicorn entry point (reload=debug, workers from settings)
        └── rest/
            ├── __init__.py         # REST sub-app + ErrorHandlerMiddleware
            ├── middlewares/         # ErrorHandlerMiddleware (catches BaseError -> JSON)
            └── routers/v1/         # API v1 endpoints
```

## Import Convention

All imports use paths relative to `src/` (which is in PYTHONPATH):

```python
from domain.common.entities import BaseEntity         # NOT src.domain...
from infrastructure.config import get_settings         # NOT src.infrastructure...
from application.utils.mediators import CommandMediator
```

## Key Patterns

### CQRS Pattern

Three types of mediators with automatic dependency resolution via Dishka:

**Commands** (write operations):
```python
@dataclass(frozen=True)
class CreateUserCommand(BaseCommand):
    user_id: int
    email: str

@dataclass
class CreateUserCommandHandler(BaseCommandHandler):
    user_service: UserService
    unit_of_work: UnitOfWork

    async def handle(self, command: CreateUserCommand) -> UserEntity:
        user = await self.user_service.create_user(...)
        await self.unit_of_work.commit()
        return user

# Register in CommandMediatorProvider:
command_mediator.register_handler(CreateUserCommand, CreateUserCommandHandler)

# Usage:
result = await command_mediator.send(command=CreateUserCommand(...))
```

**Queries** (read operations):
```python
@dataclass(frozen=True)
class GetUserQuery(BaseQuery):
    user_id: int

@dataclass
class GetUserQueryHandler(BaseQueryHandler):
    user_reader: UserReader

    async def handle(self, query: GetUserQuery) -> UserDTO:
        return await self.user_reader.get_by_id(query.user_id)

# Register and use:
query_mediator.register_handler(GetUserQuery, GetUserQueryHandler)
users = await query_mediator.query(query=GetUserQuery(...))
```

**Events** (domain events — parallel execution):
```python
@dataclass
class UserCreatedEventHandler(BaseEventHandler):
    async def handle(self, event: UserCreatedEvent) -> None:
        ...

# Register multiple handlers for same event:
event_mediator.register_handlers(event_type=UserCreatedEvent, handler_types=[Handler1, Handler2])

# Publish (runs all matching handlers in parallel via asyncio.gather):
await event_mediator.publish(events=[event1, event2])
```

EventMediator uses `isinstance()` to match events — handlers registered for a parent class will fire for all subclasses. `IntegrationEventHandlerPublisher` is pre-registered for `BaseEvent`, so it runs for **every** domain event.

### Event Flow

**Domain Events -> Integration Events -> Kafka**

1. **Record domain events in service:**
```python
class UserService(BaseService):
    def create_user(self, ...):
        user = UserEntity(...)
        self.record_event(UserCreatedEvent(user_id=user.id))  # Added to _events
        return user
```

2. **Pull and publish events in command handler:**
```python
class CreateUserCommandHandler:
    async def handle(self, command: CreateUserCommand):
        user = await self.user_service.create_user(...)
        await self.unit_of_work.commit()

        events = self.user_service.pull_events()  # get + clear
        await self.event_mediator.publish(events=events)
        return user
```

3. **IntegrationEventHandlerPublisher** (auto-registered for all BaseEvent):
   - Calls `event_bus.transform(domain_event)` to find registered transformer
   - If no transformer registered -> logs debug, returns (no error)
   - If transformer found -> transforms to integration event -> calls `event_bus.publish()`

4. **Transformer** (registered in EventBusProvider):
```python
@dataclass
class UserCreatedTransformer(BaseTransformer[UserCreatedEvent, UserCreatedIntegrationEvent]):
    async def transform(self, event: UserCreatedEvent) -> UserCreatedIntegrationEvent:
        return UserCreatedIntegrationEvent(
            user_id=event.user_id,
            event_guid=event.event_guid,
            event_timestamp=event.event_timestamp,
        )
```

5. **KafkaEventBus.publish()** sends `KafkaMessage` to Kafka:
```python
KafkaMessage(
    guid=UUID7,
    type="event",
    data=integration_event.to_dict(),
    metadata={"class_name": "UserCreatedIntegrationEvent", "class_path": "infrastructure.messaging..."}
)
```

6. **Consuming from Kafka:**
```python
@kafka_router.subscriber(INTEGRATION_EVENT_TOPIC)
async def integration_event_handler(message: KafkaMessage, message_consumer: FromDishka[KafkaMessageConsumer]):
    await message_consumer.process(message)
    # Consumer dynamically imports event class from metadata, instantiates, calls event_bus.process()
```

### Value Objects

Type-safe domain primitives with automatic validation via `__init_subclass__`:

```python
# String with constraints
class EmailVO(StringVO, min_length=5, max_length=100):
    pass

# Other primitive types (all support none_allowed flag):
class AgeVO(IntegerVO, none_allowed=False): pass
class BirthDateVO(DateVO, none_allowed=True): pass
class CreatedAtVO(DateTimeVO, none_allowed=False): pass
class IsActiveVO(BooleanVO, none_allowed=False): pass

# Custom validation with GenericValueObject
@dataclass(frozen=True)
class UserAgeVO(GenericValueObject[int]):
    value: int

    def __validate__(self) -> None:
        if self.value < 0:
            raise ValidationError(message="Age cannot be negative", context={"age": self.value})

# Usage in entities
@dataclass
class UserEntity(BaseEntity):
    email: EmailVO  # Validated automatically in __post_init__
    age: UserAgeVO
```

### Dependency Injection (Dishka)

All dependencies are resolved automatically via Dishka container:

```python
from dishka import FromDishka

# In API endpoints
@router.post("/users")
async def create_user(
    dto: CreateUserDTO,
    command_mediator: FromDishka[CommandMediator],
):
    result = await command_mediator.send(command=CreateUserCommand(**dto.model_dump()))
    return {"user_id": result.id}

# In command handlers — fields injected via Dishka container.get()
@dataclass
class CreateUserCommandHandler(BaseCommandHandler):
    user_service: UserService
    unit_of_work: UnitOfWork
    event_mediator: EventMediator

    async def handle(self, command: CreateUserCommand):
        ...
```

**DI Scopes:**
- `Scope.APP` — single instance per application (mediators, settings, DB engine, session factory, event bus, message broker)
- `Scope.REQUEST` — new instance per request (DB session, UnitOfWork, IntegrationEventHandlerPublisher, KafkaMessageConsumer)

## Configuration

Environment variables use `__` delimiter (Pydantic nested settings), loaded from `.env` file:

```bash
# Application
APP__NAME='Service Name'
APP__VERSION='0.1.0'
APP__DEBUG=False            # Controls uvicorn reload and worker count

# Database (PostgreSQL with asyncpg)
DATABASE__URL=postgresql+asyncpg://user:pass@host:port/db
DATABASE__POOL_SIZE=5
DATABASE__MAX_OVERFLOW=10
DATABASE__POOL_TIMEOUT=30

# Kafka (with SASL support)
KAFKA_BROKER__BOOTSTRAP_SERVERS=localhost:9092
KAFKA_BROKER__CLIENT_ID=service-name
KAFKA_BROKER__PROTOCOL=PLAINTEXT  # PLAINTEXT | SSL | SASL_PLAINTEXT | SASL_SSL
KAFKA_BROKER__AUTH_ENABLED=False
KAFKA_BROKER__USERNAME=user       # if SASL enabled
KAFKA_BROKER__PASSWORD=pass

# Logging (structlog)
LOG__LEVEL=INFO             # DEBUG | INFO | WARNING | ERROR | CRITICAL
LOG__JSON_FORMAT=False      # True for JSON output, False for colored console

# Uvicorn
UVICORN__HOST=127.0.0.1
UVICORN__PORT=8000
UVICORN__WORKERS=1          # Ignored when APP__DEBUG=True (uses reload instead)
```

**Settings class:**
```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )

    app: AppSettings = Field(default_factory=AppSettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    kafka_broker: KafkaBrokerSettings = Field(default_factory=KafkaBrokerSettings)
    log: LogSettings = Field(default_factory=LogSettings)
    uvicorn: UvicornSettings = Field(default_factory=UvicornSettings)
```

## Error Handling

**Error hierarchy:**
```
BaseError(Exception)              # code=500, message, context dict, __getattr__ for context
├── BaseDomainError               # Domain layer errors
│   └── ValidationError           # code=400, value object validation
└── BaseApplicationError          # Application layer errors
    ├── RepoError                 # Repository operation failure
    ├── CommitError               # UnitOfWork commit failure
    └── RollbackError             # UnitOfWork rollback failure
```

**Error features:**
- `context: dict` — additional error data
- Attribute access to context fields: `error.user_id` -> `error.context["user_id"]`
- Message formatting with defaultdict: `"User {user_id} not found"` auto-fills from context, missing keys become `[missing]`

**ErrorHandlerMiddleware:**
- Catches `BaseError` -> returns `ORJSONResponse(status_code=error.code, content={"message": ..., "context": ...})`
- Catches generic `Exception` -> 500 (with `str(error)` in debug mode, `"Internal error."` otherwise)

## Structured Logging

Uses `structlog` with `orjson` for structured logging:

```python
from infrastructure.log import get_logger

logger = get_logger(__name__)

logger.info("User created", user_id=user.id, email=user.email)
logger.error("Failed to process", error=str(e), user_id=user_id)
```

**Features:**
- Colored console output in dev (green=INFO, yellow=WARNING, red=ERROR)
- JSON format for production (`LOG__JSON_FORMAT=True`)
- Automatic timestamp (UTC), process info, thread info, callsite tracking
- Library loggers managed (uvicorn, fastapi, sqlalchemy, faststream, aiokafka) — propagation disabled

**Console output format:**
```
[2025-01-23 10:15:30.123456Z] [INFO    ] [MainProcess (PID=12345) - MainThread (TID=456)] [src.user_service | app.py:42] User created | user_id=123 email='user@example.com'
```

## DI Providers (Dishka)

All providers are registered in `src/infrastructure/ioc/__init__.py`:

```python
LIST_PROVIDERS = [
    DatabaseProvider(),           # AsyncEngine (APP), session_factory (APP), AsyncSession (REQUEST), UoW (REQUEST)
    CommandMediatorProvider(),    # CommandMediator (APP)
    EventMediatorProvider(),      # EventMediator (APP) + IntegrationEventHandlerPublisher (REQUEST)
    QueryMediatorProvider(),      # QueryMediator (APP)
    EventBusProvider(),           # KafkaEventBus / EventBus (APP)
    MessageBrokerProvider(),      # KafkaBroker (APP), KafkaMessageBroker (APP), KafkaMessageConsumer (REQUEST)
    SettingsProvider(),           # Settings (APP)
]

container = make_async_container(*LIST_PROVIDERS)
```

**Adding new handlers:**
```python
# In CommandMediatorProvider:
@provide(scope=Scope.APP)
async def get_command_mediator(self, container: AsyncContainer) -> CommandMediator:
    mediator = CommandMediator(container=container)
    mediator.register_handler(CreateUserCommand, CreateUserCommandHandler)
    return mediator

# In EventBusProvider — register transformers:
event_bus.register_transformer(UserCreatedEvent, UserCreatedTransformer)

# In EventBusProvider — register integration event handlers:
event_bus.register_handlers(UserCreatedIntegrationEvent, [NotifyHandler, AuditHandler])
```

## Key Files

| File | Purpose |
|------|---------|
| `src/presentation/api/__init__.py` | `create_app()` factory, lifespan, Kafka router setup |
| `src/presentation/api/__main__.py` | Uvicorn entry point (reload/workers from settings) |
| `src/presentation/api/rest/__init__.py` | REST sub-app with ErrorHandlerMiddleware |
| `src/infrastructure/config/settings.py` | Pydantic Settings with env_file and nested delimiter |
| `src/infrastructure/ioc/__init__.py` | DI container with LIST_PROVIDERS |
| `src/infrastructure/messaging/topics.py` | Kafka topic constants |
| `src/infrastructure/messaging/event_bus/event_bus.py` | KafkaEventBus facade (transform, publish, process) |
| `src/infrastructure/messaging/event_bus/event_registry.py` | IntegrationEventRegistry (transformers + handlers) |
| `src/infrastructure/messaging/event_bus/event_handler.py` | IntegrationEventHandlerPublisher (domain -> kafka bridge) |
| `src/infrastructure/log/setup.py` | Logging configuration |
| `src/domain/common/services/base_service.py` | BaseService with event recording/pulling |
| `src/domain/common/exceptions/base/base_error.py` | BaseError with context and message formatting |

## Endpoints

- `GET /health` — Health check (returns name, version, status)
- `GET /metrics` — Prometheus metrics
- `* /api/v1/*` — API routes (mounted as sub-app at `/api/`)

## UUID Strategy

- **Domain entities:** `uuid4` (random)
- **Domain events:** `uuid7` (time-sortable)
- **Integration events:** `uuid7` (Pydantic dataclass)
- **Kafka messages:** `uuid7`

## Layer Rules & Best Practices

### Dependency Rules
1. **Domain** — Never imports from other layers (pure Python, no framework dependencies)
2. **Application** — Imports domain only (use cases, handlers, interfaces)
3. **Infrastructure** — Implements domain/application interfaces (technical details)
4. **Presentation** — Uses application layer via DI (API endpoints)

### Important Conventions

**Async Everything:**
- All DB operations use `AsyncSession` with `asyncpg`
- All message broker operations are async
- All handlers are `async def handle(...)`

**Transactions:**
- Use `UnitOfWork.commit()` after all write operations
- Wrap in try/except and call `UnitOfWork.rollback()` on errors
- Pull events AFTER commit to ensure data consistency

**Event Handling:**
- Record events in services: `self.record_event(event)` (appends to `_events`)
- Pull events in handlers: `service.pull_events()` (returns copy and clears)
- Publish via EventMediator: `await event_mediator.publish(events=events)` (keyword-only)
- EventMediator runs all matching handlers in parallel via `asyncio.gather()`

**Event Transformer Registration:**
- Register transformers in `EventBusProvider`: `event_bus.register_transformer(DomainEvent, Transformer)`
- Register integration event handlers: `event_bus.register_handlers(IntegrationEvent, [Handler1, Handler2])`
- IntegrationEventHandlerPublisher silently skips events without registered transformers

**Mediator Registration:**
- Commands: one handler per command type (`register_handler`)
- Queries: one handler per query type (`register_handler`)
- Events: multiple handlers per event type (`register_handlers`), all run in parallel

**Value Objects:**
- Always frozen dataclasses (`@dataclass(frozen=True)`)
- Implement `__validate__()` for custom validation
- Raise `ValidationError` with context on validation failure
- Use `__init_subclass__` for class-level configuration (min_length, max_length, none_allowed)

## Development Workflow

**Adding a new feature:**
1. Define domain entities and value objects in `src/domain/contexts/<context>/`
2. Create domain events if needed
3. Create command/query in `src/application/contexts/<context>/`
4. Create handler that uses domain services
5. Register handler in appropriate mediator provider (`src/infrastructure/ioc/providers/mediators/`)
6. Create API endpoint in `src/presentation/api/rest/routers/v1/endpoints/`
7. Create integration event + transformer if cross-service communication needed
8. Register transformer in `EventBusProvider`

**Database changes:**
1. Create/update SQLAlchemy models in `src/infrastructure/database/models/definitions/`
2. Create mapper in `src/infrastructure/database/mappers/definitions/`
3. Create repository in `src/infrastructure/database/repositories/definitions/`
4. Create reader in `src/infrastructure/database/readers/definitions/` (for queries)
5. Run `alembic revision --autogenerate -m "description"`
6. Review and edit migration file
7. Run `alembic upgrade head`

**Testing locally:**
```bash
docker-compose up -d        # PostgreSQL (5432) + Kafka (9092, KRaft mode)
alembic upgrade head
python -m src.presentation.api
# or with reload:
uvicorn src.presentation.api:create_app --factory --reload
```

## Docker

- **PostgreSQL 17.2** on `localhost:5432` (default: postgres/123456789)
- **Apache Kafka** (KRaft mode, single broker) on `localhost:9092`, 3 partitions
- **Dockerfile**: multi-stage build (Python 3.14-slim-trixie, uv for dependency export)