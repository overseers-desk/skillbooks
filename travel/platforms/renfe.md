# Renfe — platform module

Read before getting a Renfe invoice or managing a Renfe booking. Renfe's own site priced and charged the ticket seen in euros.

## Terms on its pages

- **Localizador**: the booking reference, a short code of letters and digits.
- **Código de billete** / **Nº billete**: the ticket number, a long number printed on the ticket.
- **Número de factura**: the number of an invoice already issued; there is none until one is requested.

## Invoices

The ticket PDF ends with a "copia para cliente", a card-charge receipt showing the VAT. It proves payment; it is not an invoice to a company. An invoice in a company's name (factura) exists only once someone asks for it. For a ticket bought in a signed-in account, it is asked for from that account. Renfe's help page on invoices has a separate section for tickets bought without an account, not read so far.

How the site is arranged, as seen on a ticket bought in a signed-in account in December 2026:

- **Trips belong to the buying account.** One account buys for several traveller profiles, so a trip is found under the buyer's login, whoever travelled.
- **Billing details are one set per account**, under Mis datos → Datos de facturación: entity type, name, NIF, fiscal address. An invoice can be addressed only to the tax number saved there, as the invoice page notes beside its DNI/CIF field. Saving a company there addresses every later invoice from that account to the company, until the details are changed.
- **Two places carry the word factura and do different things.** Solicitar factura, inside a trip's detail under Mis viajes, issues an invoice. Mis facturas only searches invoices already issued. For a ticket nobody has asked an invoice for, it answers "No hay facturas disponibles": not requested yet, which is not the same as unavailable.
- **Issuing has two stages.** On the Solicitar factura page each ticket is a row with a DNI/CIF field and a tick box. Generar facturas first shows a preview of the invoice as it would be issued, with its address and items. Confirmar is the step that issues it. The row then shows the status Generada and a PDF icon.
- **The PDF comes down through the browser**, into that browser's download folder, under a code-like file name. An agent driving someone else's browser may not see that folder. In the case seen, the agent found nothing, and the file was in the owner's own download folder.
