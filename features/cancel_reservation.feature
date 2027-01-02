Feature: Cancel a reservation
  As a charity I want to cancel if plans change
  so that the food can go to someone else.

  Scenario: Cancel before the deadline
    Given I am logged in as a "Recipient"
    And I have reserved a listing with a deadline at 18:00
    When I cancel my reservation at 17:00
    Then my reservation is cancelled
    And the listing shows "Available"

  Scenario: Cancel after the deadline
    Given I am logged in as a "Recipient"
    And I have reserved a listing with a deadline at 18:00
    When I cancel my reservation at 18:01
    Then my reservation is cancelled
    And the listing shows "Expired"

  Scenario: An admin can cancel for the charity
    Given a listing that a charity has reserved
    And I am logged in as an "Admin"
    When I cancel the reservation of the charity
    Then the reservation of the charity is cancelled

  Scenario Outline: Nobody else can cancel, not even with the direct link
    Given a listing that a charity has reserved
    And I am logged in as <person>
    When I cancel the reservation of the charity
    Then I get a 403 response
    And the reservation of the charity is still active

    Examples:
      | person                |
      | another charity       |
      | the donor of the food |

  # @wip until the expiry command of FB-11 is on main
  @wip
  Scenario: The expiry command was faster
    Given I am logged in as a "Recipient"
    And I have reserved a listing with a deadline at 18:00
    And the expiry command runs at 18:01
    When I cancel my reservation at 18:01
    Then I see a message that the reservation is not active any more
    And the listing shows "Expired"

  # FB-29: the switch stops only new reservations
  Scenario: Cancel while the reservations switch is off
    Given I am logged in as a "Recipient"
    And I have reserved a listing
    And the reservations switch is off
    When I cancel my reservation
    Then my reservation is cancelled
