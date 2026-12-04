# Inventory is the record; Todoist is the remaining action

Use the existing project-wide inventory ledger, not an appliance-specific substitute list. Read its actual schema before extending it; preserve rows, formulas, IDs and source history. A PM package does not itself create a second ledger.

## Record independent facts
A single ordered status ladder loses information. Keep procurement, delivery and location distinct:
- Procurement: **needs order**, **ordered**, **purchased**, canceled/returned when supported. Selection is not purchase. Ordered and purchased may coexist if payment is known; don't infer payment merely from order placement.
- Delivery: not scheduled, requested date/window, confirmed date/window, shipped/in transit, **received**; distinguish partial receipt and damage if applicable.
- On-site: unknown, **on-site** at recorded location, stored elsewhere. Delivery does not prove installation or even arrival at the jobsite.
- Identity: item/model, quantity/unit, room/use, source/order/receipt reference where relevant, and stable row/item ID.
- Evidence: who reported the fact, when, source link, last checked date and unresolved conflict. Record the project owner's confirmation as valid provenance even before a receipt link is available.

Requested delivery is not confirmed arrival. Keep separate requested and confirmed dates, each with evidence. If the source provides only a window or an estimate, retain that precision. Never invent a date to fill a cell. A new conflicting report adds a flagged discrepancy; it does not silently downgrade a known purchase to needs order.

## Known-purchase regression
When a current source records an item purchased, preserve that provenance. Check actual delivery/location evidence rather than creating another shopping or purchase-verification workflow. If a genuine delivery action remains, update the matching existing card with the fact; otherwise, after duplicate search, prepare a proposal in the project intake for the project owner to approve. A purchase fact alone is not a request to create a card. A conflicting new report is a discrepancy to resolve, not automatic loss of known procurement history.

## Across the project
Apply the same model to appliances, fixtures, tile, hardware, panels and other materials, not just the refrigerator. Group related inventory updates when useful. Separate material availability from install readiness. An authorized purchase action is not authority to spend money; orders, payment, substitutions and consequential commitments still need the applicable approval.
