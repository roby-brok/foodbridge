@wip
Feature: Expired food cannot be reserved
  As FoodBridge I want listings to expire at their deadline
  so that unsafe food is never collected.

  Scenario: The deadline passes while the reserve page is open
    Given I am logged in as a "Recipient"
    And an "Available" listing with a deadline at 18:00
    And I opened the reserve page at 17:59
    When I press Reserve at 18:01
    Then the reservation is refused
    And I see a message that the food has expired

  Scenario: The command saves the Expired status
    Given an "Available" listing with a deadline at 18:00
    When the expiry command runs at 18:01
    Then the listing is saved as "Expired"

  # also when the food was collected and the donor forgot to confirm it
  Scenario: The command cancels an open reservation
    Given a listing that a charity has reserved, with a deadline at 18:00
    When the expiry command runs at 18:01
    Then the listing is saved as "Expired"
    And the reservation of the charity is cancelled

  Scenario Outline: The command leaves other food alone
    Given <listing> listing with a deadline at 18:00
    When the expiry command runs at <time>
    Then the listing is saved as "<status>"

    Examples:
      | listing        | time  | status    |
      | an "Available" | 17:59 | Available |
      | a "Collected"  | 18:01 | Collected |

  Scenario: The second run changes nothing
    Given an "Available" listing with a deadline at 18:00
    And the expiry command runs at 18:01
    When the expiry command runs again at 18:02
    Then it says that it changed 0 listings
