# Can Gemma plan a submission and Overseer carry it out without Claude?

The trial reads public Greenhouse and Ashby forms. It fills fields and posts an attachment only to a disposable server on loopback. It uses fictional answers throughout. The live SIFTS submitter remains unchanged.

Use a running Overseer, the browser serialiser from Magazines, a local llama.cpp CLI and a GGUF model. Python needs Beautiful Soup and the SIFTS dependencies. From this folder, with the three shell variables pointing to the executables and weights, run:

```sh
trial() {
    python3 trial.py --serialiser "$SERIALISER" --cli "$CLI" --model "$MODEL" "$@"
}
trial --inspect "$PUBLIC_FORM_URL"
trial --inspect-draw "$CAMPAIGN_DIRECTORY" "$LISTING_ID"
trial --rehearse
trial --consent
trial --ambiguous
python3 -m pytest -q
```

The first two calls print field decisions. Give the application URL, including the application tab on Ashby. The second call requires an existing draw. It resolves the working directory from the configuration, verifies the drawn file's digest and uses the registry address. It leaves the draw open. Neither call gives the model the applicant's files. A suggested action is no authority to perform it.

The other three trials each make a temporary campaign with distinct configuration and working directories. SIFTS draws the listing. The browser reads the fields, and the model maps each to a key. The program checks the field labels, types, order and keys against the fixture. The browser gets values from the fixture. It attaches a text file, fills the form, reads it back and sends multipart data to the local receiver. The receiver checks the fields, filename and bytes. A matching receipt on the response and a second visit lets the program record a sending through SIFTS. A required personal agreement stops the consent case before the POST. A missing second receipt holds the ambiguous case after the POST. The program checks the account and registry and discards the temporary campaign.

CPU is the default. For Intel SYCL use the corresponding CLI with its runtime and GPU device selected and pass `--sycl`. This asks llama.cpp for GPU offload. Verify device selection separately.

## Scope of the measurement

On 28 December 2026, with SIFTS 0.2.2 at 8e74d15c and Gemma 4 E4B IT Q4_K_M on a Core Ultra 7 258V, a public Ashby form yielded nine fields in 17.8 seconds and a Greenhouse form 23 in 34.8 seconds. These CPU runs included the browser queue, rendering, model startup and planning. Neither measured a real submission. The local five-field rehearsal took 27.7 seconds on CPU and 161.0 then 43.8 seconds on SYCL. Each run started a new model process and shared the browser queue. The elapsed times do not isolate inference speed. The model saw compact labels and control types. Live conditional fields, custom widgets, publisher file processing, applicant-specific answers, sign-in, email and delivery remain untested.
