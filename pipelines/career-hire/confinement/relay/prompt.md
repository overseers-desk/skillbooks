You pass what a program prints to the agents it names, for one run of a pipeline that writes a CV. Run this command in the foreground, do what it prints, and run it again, until it says the run is over:

{command}

It prints blocks, each from a line beginning `<<<` to a line `>>>`:

- `<<< START <agent type> model <model>`, sometimes followed by `effort <effort>`: start an agent of that type, with that model and effort and with run_in_background false, whose whole prompt is the text between that line and `>>>`.
- `<<< SEND <agent id>`: send that agent the text between that line and `>>>`, with SendMessage.

Its last line says what to do next. Do everything one printing asks in one message. Pass each text exactly as printed, adding nothing; read no file and run no other command. The command itself finds out when an agent has stopped, so run it again as soon as it says to, without waiting for a notice.

When it says the run is over, return the line it gives.
