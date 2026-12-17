# QuickBite Architecture

```mermaid
flowchart TB
  C[Customer Browser] --> ALB[AWS Application Load Balancer]
  ALB --> FE[React-style static frontend]
  FE --> GW[API Gateway]
  GW --> U[User Service]
  GW --> R[Restaurant Service]
  GW --> M[Menu Service]
  GW --> S[Search Service]
  GW --> CART[Cart Service]
  GW --> O[Order Service]
  O --> P[Payment Service]
  O --> I[Inventory Service]
  O --> D[Delivery Service]
  O --> T[Tracking Service]
  O --> N[Notification Service]
  GW --> REV[Review Service]
  S --> R
  S --> M
  CART --> M
```

## Order workflow

```mermaid
sequenceDiagram
  actor Customer
  participant UI as Frontend
  participant GW as API Gateway
  participant Cart as Cart Service
  participant Order as Order Service
  participant Stock as Inventory Service
  participant Pay as Payment Service
  participant Delivery as Delivery Service
  participant Track as Tracking Service
  participant Notify as Notification Service
  Customer->>UI: Add menu item
  UI->>GW: POST /cart/items
  GW->>Cart: Add item
  Cart->>Cart: Validate item with Menu Service
  Customer->>UI: Place order
  UI->>GW: POST /orders
  GW->>Order: Create order
  Order->>Cart: Read cart
  Order->>Stock: Reserve stock
  Order->>Pay: Mock payment
  Order->>Delivery: Assign partner
  Order->>Track: Create tracking event
  Order->>Notify: Send confirmation
  Order-->>UI: Confirmed order
```

## Deployment topology

```mermaid
flowchart TB
  Internet --> ALB
  subgraph AWS
    subgraph VPC
      ALB --> Ingress[ALB Ingress Controller]
      subgraph EKS[Amazon EKS]
        Ingress --> Frontend[Frontend Pods]
        Frontend --> Gateway[API Gateway Pods]
        Gateway --> SVC[12 Microservice Deployments]
      end
      ECR[Amazon ECR] -. image pulls .-> EKS
    end
  end
  Terraform[Terraform] --> VPC
  Terraform --> EKS
  Terraform --> ECR
```

## Important implementation boundaries

- The 12 application services are independent FastAPI applications and have their own Dockerfiles.
- API Gateway and frontend are additional supporting workloads, not included in the 12-service count.
- This learning/demo edition stores data in process memory. Restarting a pod loses its records. Replace the in-memory stores with per-service persistent databases before production use.
- The order flow is synchronous and illustrative. Production order processing should use a saga/outbox pattern, idempotency keys, durable messaging and compensating actions.
- Payment is simulated and never charges a real card.
