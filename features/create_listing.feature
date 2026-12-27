Feature: Create a surplus-food listing
  As a donor I want to list surplus food with category, quantity, location and deadline
  so that charities can find it.

  Scenario: Create a valid listing
    Given I am logged in as a donor
    When I create a listing with a category, quantity, location and a deadline tomorrow
    Then the listing is saved as "Available"
    And another logged-in user can see it

  Scenario Outline: A required field is missing
    Given I am logged in as a donor
    When I create a listing without "<field>"
    Then the listing is not saved
    And I see a message about "<field>"

    Examples:
      | field    |
      | title    |
      | category |
      | quantity |
      | location |
      | deadline |

  Scenario Outline: Quantity must be above 0
    Given I am logged in as a donor
    When I create a listing with quantity <quantity>
    Then the listing is not saved

    Examples:
      | quantity |
      | 0        |
      | -1       |

  Scenario: Deadline in the past
    Given I am logged in as a donor
    When I create a listing with a deadline one hour ago
    Then the listing is not saved
    And I see a message that the deadline must be in the future

  Scenario: A charity cannot create a listing
    Given I am logged in as a recipient
    When I open the create listing page
    Then I get a 403 response
