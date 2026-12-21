# Shiptivity: ideas to increase daily active users

## What the data shows
- Average DAU went from 3.35 before the Kanban release (2018-06-02) to 11.79 after. DAU was already rising in May, so the release may not explain the whole increase.
- Monthly average DAU fell from 12.9 (July 2018) to 10.2 (January 2019).
- 58 cards are in progress, and have been for 54 days on average. 44 cards are in backlog, for 102 days on average.
- 21 of 100 users have not logged in since before 2019-01-02.

Targets below are assumptions to test with an A/B test, not forecasts.

## 1. Stale card reminders
- **Hypothesis:** Users come back more often if they are told which of their cards are stuck.
- **Expected impact:** Average DAU from about 10.2 (January) to 11.5, and fewer long-stuck cards.
- **Feature:** Cards get an owner. A card unchanged for 14 days is highlighted, and its owner gets a daily digest with a link to it.

```
+-- In progress ------------------+
| Kunde Group        ! 21 days    |
| Owner: Dawna       [Move] [Note]|
+---------------------------------+
```

## 2. Activity feed with @mentions
- **Hypothesis:** Users log in more when teammates' actions concern them directly.
- **Expected impact:** 10% higher DAU among users who receive at least one mention.
- **Feature:** Comments on cards, @mentions, and a feed of card moves since the last visit.

```
[Board]  [Activity (3)]
- Tama moved "Russel, Wilderman and Mante" to Complete
- Nadene mentioned you: "@Dawna please review"
```

## 3. Win-back email for inactive users
- **Hypothesis:** Some inactive users will return if they see what changed on the board.
- **Expected impact:** If 7 of the 21 inactive users return and are as active as the average user (about 12% of days), DAU rises by about 0.8.
- **Feature:** After 14 days without a login, send one email summarising board changes, with a link back.

```
14 days inactive -> email summary -> click -> board with changes highlighted
```

## Data needed next
`card_change_history` has no user ID, so card moves cannot be linked to logins. Recording who made each change would let us test ideas 1 and 2.
