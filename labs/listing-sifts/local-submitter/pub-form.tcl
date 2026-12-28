# A shell page can finish loading before its form arrives.
proc serialiser_run {argsList} {
    set url [lindex $argsList 0]
    if {![regexp {^https://(jobs\.ashbyhq\.com|job-boards\.greenhouse\.io)/} $url]} {
        error "unsupported form host"
    }
    nav $url
    for {set n 0} {$n < 12} {incr n} {
        if {[eval {document.querySelector('input[type=file]') !== null}]} {
            emit [json::write string [dump]]
            return
        }
        dwell 1
    }
    error "no file control appeared"
}
