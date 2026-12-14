# Renfe — platform module

Read before getting a Renfe invoice or managing a Renfe booking. Renfe sells in euros only.

## Terms on its pages

- **Localizador**: the booking reference, six characters.
- **Código de billete** / **Nº billete**: the ticket number, thirteen digits.
- **Número de factura**: the number of an invoice already issued; there is none until one is requested.

## Invoices

The ticket PDF ends with a "copia para cliente" card-charge receipt showing the VAT. That receipt is no invoice to a company: a full invoice (factura) to a tax number is issued only on request, from the account that bought the ticket.

- One account buys for several traveller profiles, so the trip sits in the buyer's account whoever travels.
- The invoice goes only to the tax number saved in that account's billing details (Mis datos → Datos de facturación: entity type, name, NIF, fiscal address). A company invoice needs the company's details there first.
- Request it from Mis viajes: open the trip (it can be found by localizador), then Solicitar factura. Enter the tax number in the DNI/CIF field, tick the ticket, press Generar facturas, check the preview and press Confirmar. The row's status turns to Generada and its PDF icon downloads the invoice.
- Mis facturas only searches invoices already issued. For a ticket whose invoice was never requested it answers "No hay facturas disponibles".
