@wip
Feature: Confirm a collection
  As a donor I want to confirm the food was picked up
  so that the status is correct.

  Scenario: The donor confirms the collection
    Given a listing that a charity has reserved
    And I am logged in as the donor of the food
    When I confirm the collection
    Then the listing shows "Collected"
    And the reservation of the charity is collected

  Scenario: An admin can confirm for the donor
    Given a listing that a charity has reserved
    And I am logged in as an "Admin"
    When I confirm the collection
    Then the listing shows "Collected"
    And the reservation of the charity is collected

  Scenario Outline: Nobody else can confirm, not even with the direct link
    Given a listing that a charity has reserved
    And I am logged in as <person>
    When I confirm the collection
    Then I get a 403 response
    And the reservation of the charity is still active

    Examples:
      | person          |
      | another donor   |
      | that charity    |
      | another charity |

  Scenario Outline: The collection can be confirmed only before the deadline
    Given a listing that a charity has reserved, with a deadline at 18:00
    And I am logged in as the donor of the food
    When I confirm the collection at <time>
    Then the listing shows "<status>"

    Examples:
      | time  | status    |
      | 17:59 | Collected |
      | 18:00 | Expired   |

  Scenario: Food that nobody has reserved cannot be confirmed
    Given an "Available" listing with a deadline at 18:00
    And I am logged in as the donor of the food
    When I confirm the collection at 17:00
    Then the listing shows "Available"
