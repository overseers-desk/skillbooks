# Only the disposable loopback form. No site or model supplies JavaScript.
proc serialiser_run {argsList} {
    lassign $argsList url payload
    if {![regexp {^http://127\.0\.0\.1:[0-9]+/[a-f0-9]{32}$} $url]} {
        error "expected local fixture"
    }
    nav $url --wait 1
    set js {(async () => {
        const input = JSON.parse(PAYLOAD);
        const form = document.forms[0];
        if (location.href !== input.url || !form || form.action !== input.url ||
            form.id !== 'trial' || form.elements.length !== input.values.length) {
            throw Error('different form');
        }
        const controls = Array.from(form.elements);
        const expected = input.values;
        for (const [i, field] of controls.entries()) {
            if (field.name !== expected[i].key || !field.required) throw Error('field changed');
            if (field.type === 'file') {
                const file = new File([input.text], expected[i].value, {type: 'text/plain'});
                const transfer = new DataTransfer();
                transfer.items.add(file);
                field.files = transfer.files;
                field.dispatchEvent(new Event('change', {bubbles:true}));
            }
        }
        for (const [i, field] of controls.entries()) {
            if (field.type === 'file') continue;
            field.value = expected[i].value;
            for (const kind of ['input','change']) field.dispatchEvent(new Event(kind,{bubbles:true}));
        }
        const data = new FormData(form);
        for (const {key,value} of expected) {
            const actual = data.get(key);
            if (actual instanceof File ? actual.name !== value || await actual.text() !== input.text
                                       : actual !== value) throw Error('readback mismatch');
        }
        if (!form.checkValidity()) throw Error('invalid form');
        const resp = await fetch(input.url, {method:'POST', body:data,redirect:'error',mode:'same-origin'});
        if (!resp.ok) throw Error('not confirmed');
        return await resp.text();
    })()}
    set first [eval [string map [list PAYLOAD [json::write string $payload]] $js]]
    nav $url --wait 1
    set second [eval {document.body.innerText.trim()}]
    emit [json::write array [json::write string $first] [json::write string $second]]
}
