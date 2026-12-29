@wip
Feature: No duplicate reservations
  As FoodBridge I want one active reservation per listing
  so that two charities never travel for the same food.

  Scenario: The second charity is refused
    Given a listing that a charity has reserved
    And I am logged in as another charity
    When I reserve the same listing
    Then I see the message "Sorry, this food has just been reserved."
    And I am on the food list
    And the listing has one active reservation

  Scenario: Two charities press Reserve at the same moment
    Given two charities have the reserve page of the same listing open
    When both press Reserve at the same moment
    Then the listing has one active reservation
    And the slower charity sees the message "Sorry, this food has just been reserved."

  Scenario: The same charity presses Reserve twice
    Given I am logged in as a "Recipient"
    And I have reserved a listing
    When I reserve the same listing
    Then I see the message "You have already reserved this food."
    And the listing has one active reservation

  Scenario Outline: Cancelled food can be reserved again
    Given a charity has reserved a listing and cancelled it
    When <who> reserves the same listing
    Then the listing has one active reservation

    Examples:
      | who              |
      | the same charity |
      | another charity  |
