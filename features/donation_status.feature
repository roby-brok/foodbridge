Feature: Donation status
  As any user I want to see the status of the food
  so that I know what I can do with it.

  Scenario Outline: Status is shown as text
    Given a listing with the status "<status>"
    When I open the listing
    Then I see the text "<status>"

    Examples:
      | status    |
      | Available |
      | Reserved  |
      | Collected |
      | Expired   |

  Scenario: A listing expires when the deadline passes
    Given an "Available" listing with a deadline at 18:00
    When the time is 18:01
    Then the listing shows "Expired"

  Scenario: Collected food never becomes expired
    Given a "Collected" listing with a deadline at 18:00
    When the time is 18:01
    Then the listing shows "Collected"
