# Platforms

The procedures say what to do on any trip. How one particular website, airline, hotel chain or agency works is kept here, one file per site: where it puts an invoice, what it lets you change after booking, what it gives a traveller that the trip has to ask for. A person or an agent working the trip reads the same file. Driving a site from code is the job of that site's skill, where one exists, and nothing here.

A site with a file here: read its file before first using that site in a session. The situations below call for a site's file before the site is in front of you, or name more than one.

- A company pays for the booking and needs the invoice in its own name: `kiwi.md` (only before payment), `renfe.md`.
- An invoice is not in the confirmation email: `renfe.md`, `kiwi.md`, `bolt.md`.
- A hotel stay is paid with points, or points plus cash: `ihg.md`.
- A room for three or more guests, or a suite upgrade: `ihg.md`.
- A connection of eight hours or more: `qatar.md`.
- A ticket bought through an agency needs the airline's own booking reference: `kiwi.md`, `qatar.md`.
- A ticket bought through an agency has to be changed, or a connection between separate tickets was missed: `kiwi.md`.
- Choosing which currency to pay in: `kiwi.md`.
- Flights paid with points: `qantas.md`.
