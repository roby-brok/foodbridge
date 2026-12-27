Feature: Register an organisation
  As a donor or charity I want to register my organisation with a role
  so that I can use FoodBridge.

  Scenario Outline: Register with an allowed role
    Given I am on the registration page
    When I register with a username, organisation, email, password and the role "<role>"
    Then my account is created with the role "<role>"

    Examples:
      | role      |
      | Donor     |
      | Recipient |

  Scenario: Admin cannot be chosen
    Given I am on the registration page
    Then the role "Admin" is not offered

  Scenario: A forged request for the Admin role is refused
    When I send the registration form with the role "Admin"
    Then no account is created

  # The User model allows an empty organisation, so the form must check it
  Scenario: Organisation is missing
    When I register without an organisation
    Then no account is created
    And I see a message that organisation is required
