# How a transfer is assessed

Use scheduled interchange datetimes plus nonnegative delays, on a single IST calendar. Scheduled departure must follow arrival by at most 72 hours. An actual negative gap is allowed.

Available minutes = estimated departure minus estimated arrival. Required minutes = custom walking time + assistance + five minutes for each of heavy luggage and children + a five-minute boarding buffer. Standard adds zero, senior adds 10 and wheelchair adds 20. These are editable planning assumptions, with no verified station accessibility data.

Margin = available − required. Comfortable starts at 20, tight at 5, critical at 0 and high risk below 0. A negative margin indicates insufficient time under the selected assumptions. The connecting train may still be present.

Freshness changes at 5, 15 and over 30 minutes. Missing or stale data overrides the risk label and removes alternatives. Only the transfer requirement and clearly marked scheduled times remain visible. The active margin and deadline are withheld. The engine retains raw arithmetic for diagnostics. Consumers must gate estimates on the risk label. Simulation freezes the selected age. Manual age advances with elapsed time. A live update requires a provider observation timestamp. A failed poll does not refresh the timestamp.

A deterministic seed of 42 drives 5,000 trials. Net delay perturbation is normal with standard deviation 5, 10 or 20 minutes depending on freshness. The walking perturbation is independent and uniform from −3 to +6 minutes. Clamp total walking to at least one minute, including for passengers entering very short transfers. Count trials with nonnegative adjusted margin. This sensitivity experiment is illustrative and uncalibrated. No accuracy or catch probability is claimed.

The personal arrival deadline is the estimated onward departure minus the required time. For example, arriving at 19:30 for a 19:45 departure leaves 15 minutes. With a 25-minute walk and 5-minute buffer the deadline is 19:15. Adding 20 minutes for wheelchair assistance moves it to 18:55. The app cannot confirm accessible routes or book assistance.

Only direct departures after the expected onward departure and at or after passenger readiness qualify. De-duplicate by service and departure. Rank by earliest departure, then arrival, then name. Display at most five. Candidates are fictional in Simulation, absent in Manual and timetable-only for supported RailRadar journeys. Do not infer ticket validity. Real routing would need verified operating dates, cancellations, accessibility, multi-leg search and inventory.

## Numerical check

The unit suite compares each simulated fraction against numerical integration. At a given walking adjustment x, the chance of fitting the transfer under the assumed noise model is the standard normal cumulative probability at (margin − x) / spread. The test averages that quantity over 1,000 midpoint samples of the uniform walking adjustment, with the same one-minute floor. It checks 18 combinations of three margins, two walking times and three freshness bands within 2.5 percentage points. This checks implementation consistency only. No observed train outcomes are used.

The freshness bands use completed minutes. At ages 0–4, 5–14 and 15–30 the spread is 5, 10 and 20 minutes respectively. At 31 or more, or when no reading exists, the model returns no count. Simulation and manual inputs cannot establish actual railway running status.

## Scheduled connections

A timetable gives the planned interval and the latest arrival compatible with the selected transfer time. It does not constitute an observation. Scheduled results therefore have a separate Timetable quality label and no sensitivity count. A manual delay uses its entry time. A late, conflicting or missing live update suppresses the active verdict. This prevents a delayed connection from silently switching back to the scheduled margin.

For a selected pair, later services depart the same interchange for the chosen destination. The search includes the scheduled onward day and next day. Keep departures strictly after the adjusted onward time and no earlier than inbound arrival plus the transfer requirement. Sort feasible departures by departure time, then arrival time and train name. Display at most five. The same number on another date is a distinct service. All times are scheduled unless the two selected trains have validated observations or the user has entered delays.
