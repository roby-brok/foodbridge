Feature: Admin login
  FoodBridge staff log in to the admin site to look after the users.

  Scenario: The admin login page opens
    When I open the admin login page
    Then I see the username and password fields
