Feature: Base page for the whole site
  As the team we want one base page
  so that every screen works on a phone and is accessible.

  Scenario: The keyboard can skip the menu
    Given I am logged in as a "Donor"
    When I open the home page
    Then the first link goes to the main part of the page

  Scenario: Every field on the login page has a label
    Given I am not logged in
    When I open the login page
    Then every field has a label
