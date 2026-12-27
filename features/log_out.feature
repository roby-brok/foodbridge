Feature: Log out
  As a logged-in user I want to log out
  so that nobody else can use my account on a shared computer.

  Scenario: Every page has a log out button when I am logged in
    Given I am logged in as an "Admin"
    And a listing with the status "Available"
    When I open the food list, the listing, the listing form and the admin site
    Then every one of them has a log out button

  Scenario: After I log out I see the login page
    Given I am logged in as a "Donor"
    When I press the log out button
    Then I see the login page
    And I am not logged in

  Scenario: After I log out, a page that needs an account sends me to the login page
    Given I am logged in as a "Donor"
    And I have logged out
    When I open a page that needs an account
    Then I am sent to the login page
