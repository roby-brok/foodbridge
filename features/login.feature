Feature: Login and role-based access
  As FoodBridge I want each role to see only its own pages
  so that data and actions are protected.

  Scenario: Anonymous user is sent to login
    Given I am not logged in
    When I open a page that needs an account
    Then I am sent to the login page

  Scenario Outline: A role cannot open another role's pages
    Given I am logged in as a "<role>"
    When I open a page for "<page>"
    Then I get a 403 response

    Examples:
      | role      | page   |
      | Recipient | Donor  |
      | Donor     | Admin  |

    # The other two wrong combinations
    Examples:
      | role      | page      |
      | Recipient | Admin     |
      | Donor     | Recipient |

  Scenario: Admin can open every page
    Given I am logged in as an "Admin"
    When I open a donor page, a recipient page and an admin page
    Then every page opens

  Scenario: Wrong password
    Given a registered user
    When I log in with the wrong password
    Then I am not logged in
    And I see a clear message
