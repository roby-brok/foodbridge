@wip
Feature: Search and filter donations
  As a charity I want to filter by text, category and location
  so that I find food we can collect.

  Background:
    Given I am logged in as a "Recipient"
    And this food is on offer:
      | title            | description       | category      | location  | deadline in |
      | Mixed Vegetables | carrots, potatoes | Fruit and veg | Northtown | 3 hours     |
      | Bread and rolls  | baked today       | Bakery        | Northtown | 2 hours     |
      | White bread      | sliced            | Bakery        | Southtown | 1 hour      |

  Scenario: Without filters I see all the food, the nearest deadline first
    When I open the food list
    Then I see "White bread, Bread and rolls, Mixed Vegetables" in this order

  Scenario Outline: The default view shows only food that can be reserved
    Given a listing with the status "<status>"
    When I open the food list
    Then I do not see that listing

    Examples:
      | status    |
      | Reserved  |
      | Collected |
      | Expired   |

  Scenario Outline: One filter
    When I search by <filter> for "<value>"
    Then I see only "<found>"

    Examples:
      | filter   | value   | found                             |
      | text     | veg     | Mixed Vegetables                  |
      | text     | CARROTS | Mixed Vegetables                  |
      | category | Bakery  | White bread, Bread and rolls      |
      | location | north   | Bread and rolls, Mixed Vegetables |

  Scenario: All filters must match
    When I search for "bread" near "Northtown"
    Then I see only "Bread and rolls"

  Scenario: Nothing matches
    When I search by text for "cheese"
    Then I see a message that no food matches
    And the text filter still says "cheese"

  Scenario Outline: Every logged-in user can search
    Given I am logged in as <role>
    When I search by text for "veg"
    Then I see only "Mixed Vegetables"

    Examples:
      | role       |
      | a "Donor"  |
      | an "Admin" |
