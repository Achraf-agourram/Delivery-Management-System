```mermaid
classDiagram
 direction TB

 class Person {
  <<abstract>>
  -UUID id
  -String lastName
  -String firstName
  -String phoneNumber
  +updateIdentity(lastName: String, firstName: String) void
  +updatePhoneNumber(phoneNumber: String) void
 }

 class Sender {
  -String email
  -String address
  +createDeliveryRequest(recipient: Recipient, description: String, weight: Decimal, destinationCity: String, zone: DeliveryZone, priority: ParcelPriority) Parcel
  +getParcels() List~Parcel~
  +trackParcel(trackingNumber: String) Parcel
 }

 class Recipient {
  -String email
  -String address
  +getParcelStatus(trackingNumber: String) ParcelStatus
  +getTrackingHistory(trackingNumber: String) List~DeliveryHistory~
 }

 class Courier {
  -String vehicle
  +getAssignedParcels() List~Parcel~
  +updateParcelStatus(parcel: Parcel, newStatus: ParcelStatus, comment: String) void
  +belongsTo(zone: DeliveryZone) Boolean
 }

 class LogisticsManager {
  +getDeliveryRequests() List~Parcel~
  +assignParcel(parcel: Parcel, courier: Courier) void
  +addParcel(parcel: Parcel) void
  +updateParcel(parcel: Parcel) void
  +deleteParcel(parcel: Parcel) void
  +addSender(sender: Sender) void
  +updateSender(sender: Sender) void
  +deleteSender(sender: Sender) void
  +manageCouriers() void
  +manageDeliveryZones() void
  +getDeliveryHistory(parcel: Parcel) List~DeliveryHistory~
 }

 class DeliveryZone {
  -UUID id
  -String name
  -String postalCode
  +addCourier(courier: Courier) void
  +removeCourier(courier: Courier) void
  +containsCourier(courier: Courier) Boolean
 }

 class Parcel {
  -UUID id
  -String trackingNumber
  -String description
  -Decimal weight
  -ParcelStatus status
  -ParcelPriority priority
  -String destinationCity
  -String deliveryProofPath
  -DateTime createdAt
  +assignCourier(courier: Courier) void
  +changeStatus(newStatus: ParcelStatus, comment: String) void
  +addDeliveryProof(path: String) void
  +isCourierInDeliveryZone(courier: Courier) Boolean
  +getHistory() List~DeliveryHistory~
 }

 class DeliveryHistory {
  -UUID id
  -ParcelStatus status
  -DateTime changedAt
  -String comment
  +getEventDescription() String
 }

 class ParcelStatus {
  <<enumeration>>
  CREATED
  COLLECTED
  STORED
  IN_TRANSIT
  OUT_FOR_DELIVERY
  DELIVERED
 }

 class ParcelPriority {
  <<enumeration>>
  LOW
  NORMAL
  HIGH
  URGENT
 }

 class SortDirection {
  <<enumeration>>
  ASCENDING
  DESCENDING
 }

 class ParcelSearchCriteria {
  -String keyword
  -ParcelStatus status
  -String zoneName
  -String destinationCity
  -ParcelPriority priority
  -String sortField
  -SortDirection sortDirection
  -Integer page
  -Integer pageSize
  +validate() Boolean
 }

 class ParcelPage {
  -List~Parcel~ items
  -Integer page
  -Integer pageSize
  -Long totalItems
  -Integer totalPages
  +isEmpty() Boolean
  +hasNextPage() Boolean
 }

 class DeliveryManagementService {
  <<service>>
  +createParcel(sender: Sender, recipient: Recipient, zone: DeliveryZone, description: String, weight: Decimal, destinationCity: String, priority: ParcelPriority) Parcel
  +assignCourier(parcel: Parcel, courier: Courier) void
  +changeParcelStatus(parcel: Parcel, status: ParcelStatus, comment: String) void
  +recordDeliveryProof(parcel: Parcel, path: String) void
 }

 class SearchService {
  <<service>>
  +searchParcels(keyword: String) List~Parcel~
  +searchSenders(keyword: String) List~Sender~
  +searchCouriers(keyword: String) List~Courier~
  +filterParcels(criteria: ParcelSearchCriteria) ParcelPage
  +sortParcels(criteria: ParcelSearchCriteria) List~Parcel~
  +paginateParcels(criteria: ParcelSearchCriteria) ParcelPage
 }

 class SupportChatbot {
  <<service>>
  +answer(question: String) String
  +answerTrackingQuestion(question: String, trackingNumber: String) String
  +getParcelStatus(trackingNumber: String) ParcelStatus
  +getTrackingHistory(trackingNumber: String) List~DeliveryHistory~
 }

 Person <|-- Sender
 Person <|-- Recipient
 Person <|-- Courier
 Person <|-- LogisticsManager

 Sender "1" --> "0..*" Parcel : sends
 Recipient "1" --> "0..*" Parcel : receives
 DeliveryZone "1" --> "0..*" Courier : assigned to
 DeliveryZone "1" --> "0..*" Parcel : delivery zone
 Courier "0..1" --> "0..*" Parcel : handles
 Parcel "1" *-- "1..*" DeliveryHistory : history

 Parcel ..> ParcelStatus : uses
 Parcel ..> ParcelPriority : uses
 DeliveryHistory ..> ParcelStatus : records
 ParcelSearchCriteria ..> ParcelStatus : filters by
 ParcelSearchCriteria ..> ParcelPriority : filters by
 ParcelSearchCriteria ..> SortDirection : uses
 DeliveryManagementService ..> Parcel : manages
 DeliveryManagementService ..> DeliveryZone : validates zone
 DeliveryManagementService ..> Courier : assigns
 SearchService ..> Parcel : searches
 SearchService ..> Sender : searches
 SearchService ..> Courier : searches
 SearchService ..> ParcelSearchCriteria : uses
 SearchService ..> ParcelPage : returns
 SupportChatbot ..> Parcel : retrieves tracking information
 SupportChatbot ..> DeliveryHistory : retrieves history
 Sender ..> SupportChatbot : interacts with
 Recipient ..> SupportChatbot : interacts with
 LogisticsManager ..> DeliveryManagementService : uses
 LogisticsManager ..> SearchService : uses
 Courier ..> DeliveryManagementService : updates parcel status through
```