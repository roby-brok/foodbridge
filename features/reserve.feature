Feature: Reserve a collection
  As a charity I want to reserve available food and choose a collection time
  so that it is held for us.

  Scenario: Reserve available food
    Given I am logged in as a "Recipient"
    And an "Available" listing with a deadline at 18:00
    And the time is 12:00
    When I reserve it with the collection time 17:00
    Then my reservation is active for 17:00
    And the listing shows "Reserved"

  Scenario Outline: The collection time must be between now and the deadline
    Given I am logged in as a "Recipient"
    And an "Available" listing with a deadline at 18:00
    And the time is 12:00
    When I reserve it with the collection time <time>
    Then the reservation is <result>

    Examples:
      | time  | result  |
      | 11:59 | refused |
      | 17:59 | saved   |
      | 18:00 | refused |

  Scenario: A collection time in the past has its own message
    Given I am logged in as a "Recipient"
    And an "Available" listing with a deadline at 18:00
    And the time is 12:00
    When I reserve it with the collection time 11:59
    Then I see the message "The collection time must be in the future."

  # FB-11 and FB-12 have their own messages for expired and reserved food
  Scenario: Collected food cannot be reserved again before its deadline
    Given I am logged in as a "Recipient"
    And a "Collected" listing with a deadline at 18:00
    And the time is 12:00
    When I reserve it with the collection time 17:00
    Then the reservation is refused
    And I see the message "This food is no longer available."

  Scenario: A donor cannot reserve
    Given I am logged in as a "Donor"
    And a listing with the status "Available"
    When I open the reserve page
    Then I get a 403 response

  Scenario: An admin can open the page but cannot reserve
    Given I am logged in as an "Admin"
    And a listing with the status "Available"
    When I open the reserve page
    Then the page opens
    But I cannot save a reservation

  Scenario: The charity finds its reservation above the food on offer
    Given I am logged in as a "Recipient"
    And I have reserved a listing
    When I open the food list
    Then I see the listing under "Your reservations"
    And I do not see it in the food on offer

  Scenario Outline: Who can see which charity reserved the food
    Given a listing that a charity has reserved
    When <person> opens the listing
    Then the name of the charity is <result>

    Examples:
      | person                | result    |
      | the donor of the food | shown     |
      | that charity          | shown     |
      | an admin              | shown     |
      | another charity       | not shown |
      | another donor         | not shown |

  # FB-29
  Scenario: Nobody can reserve while the reservations switch is off
    Given the reservations switch is off
    And I am logged in as a "Recipient"
    And a listing with the status "Available"
    When I open the listing
    Then I do not see a Reserve button
    And the reserve page gives a 404 response
