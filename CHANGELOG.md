# Changelog

All notable changes to this project are listed here. The version number lives only in
`custom_components/dpmk/manifest.json`. While the number starts with 0, new features may still
change how things work.

## 0.4.12 - 2026-12-14

- **Preview in the card picker.** The departures, map and route-planner cards now show a live preview when you
  pick them for a dashboard.

## 0.4.11 - 2026-12-13

- **Fix: empty live feed.** When the live vehicle feed answered with nothing, the departures refresh failed with an
  error in the log. It now falls back to the timetable for that refresh.

## 0.4.10 - 2026-12-03

- **Fix: the same bus listed twice.** For a place with several stops (for example Heringeš and Panoráma), a bus
  that passes two of them was shown once for each, a minute apart. It is now shown once, at the first stop.

## 0.4.9 - 2026-11-28

- **Two changes.** When a search with at most one change finds nothing, the planner now also looks for trips with
  two changes (three lines), so more pairs of stops have a route.
- **Next connections when nothing leaves soon.** When there is no connection in the next 6 hours, the card shows
  the next ones up to 3 days ahead (a line may run only on weekdays or at weekends), with the day on each row.
  The saved-route sensors keep their quick search.
- **Search without diacritics.** The start and destination fields find stops whatever the accents (`kosice`,
  `heringes`), with a new suggestion list that works with the mouse, touch and the keyboard. A part of a name that
  fits only one stop is accepted when you leave the field.
- **Fix: lines RA8 and 51.** They list their last stop twice, which made every search through them fail with
  "planner not available". They work now.

## 0.4.8 - 2026-11-28

- **The clear button (✕) is always visible** under the swap button, so a route can be cleared at any time. It
  also works with only one stop chosen, and it empties a field holding text that is not a stop.

## 0.4.7 - 2026-11-28

- **Fix: the clear button (✕) now shows every time.** It appeared only when a saved route was loaded, not after
  choosing stops in the fields. The same fix makes the "+ Uložiť" favourite button show as soon as both stops
  are chosen.

## 0.4.6 - 2026-11-28

- **Clear button on the route card**: a red ✕ under the swap button empties the start, the destination and the
  result, and the card forgets the last route on this device. It shows only when something is chosen. The mode,
  the time, the walk switch and the favourites stay. Default stops from the card settings (`from_stop`,
  `to_stop`) come back the next time the card opens.

## 0.4.5 - 2026-11-25

- **Favourites row wraps** onto more lines instead of scrolling sideways, so the "+ Uložiť" and edit buttons are
  always visible on a phone. A very long name is shortened with "…".
- **Clear delete button** in the favourites edit mode: a red "Zmazať" / "Delete" instead of a small icon.
  Card-only update: a page refresh is enough to get it.

## 0.4.4 - 2026-11-25

- **Favourite routes on the route card**: save a pair of stops with a name (and the way back with one tick) and
  start it again with one tap. A small edit mode renames, reorders and deletes them, with an undo for a deleted
  one. They are kept in your Home Assistant user data (the same on every device), or in the browser when that
  is not available, and shared by all route cards. Fixed favourites can be listed in the card settings
  (`favourites`). `show_favourites: false` hides the row (new editor option "Show favourite routes").
  This update changes only the card file, so a page refresh is enough to get it.

## 0.4.3 - 2026-11-23

- **Walk switch on the route card**: a "🚶 Chôdza / Walk" button next to Teraz / Odchod / Príchod turns walking to a
  nearby stop on or off without opening the settings. On uses the card's `walk` distance (300 m when none is
  set). The choice is remembered in the browser; the card starts with the switch on when `walk` is set.
  `show_walk: false` hides the switch (new editor option "Show the walk switch").
- **A new card file is picked up by a page refresh.** The card is now served from a fixed address and the browser
  checks it on every load (a small "unchanged" answer when nothing changed). Before, the address carried a
  version token that was only computed when Home Assistant started, so an updated card file could keep
  showing the old card until then. Changes that only touch the card need no restart; changes to the Python
  part of the integration are still loaded only when Home Assistant starts.
- **The card is loaded as in 0.3.x** (one extra module URL). Versions 0.4.0 to 0.4.2 also added it to the
  dashboard resources (the 0.3.2 attempt never took effect because of a wrong call); that is gone, and a
  resource entry left by those versions is removed once Home Assistant has started.

## 0.4.2 - 2026-11-23

- **Walking to a nearby stop at the start and the end** (route card and saved routes), off by default. When the stops you
  picked give fewer than three connections, the planner also tries stops within a short walk of the start and of
  the destination, for example when no bus runs from your stop at night but a line runs one stop away. The
  walk is shown on the connection, you set off earlier by the walking time, and the arrival includes the walk
  at the end. The distance is a setting: `walk` on the card (editor: "Walk to a nearby stop") and "Walk to a
  nearby stop" in the options of a saved route. It is 0 (off) by default; try 300 m (about one stop); 600 m at most.
  The saved-route sensor gets `walk_start` and `walk_end` attributes.

## 0.4.1 - 2026-11-23

- **Route planner: the last stop of every line direction is now known.** The line pages of dpmk.sk leave out
  the final stop (for example Madridská for N1, Staničné námestie for the night lines toward the station,
  Exnárova for line 35), so the planner could not find a trip ending there. Night buses toward the station
  seemed to stop one stop early, at Senný trh; that was this gap. The stop lists are now completed from the
  timetable pages. DPMK publishes no times at a last stop, so the arrival there is estimated from the stops
  before it (the usual gap, 1 to 5 minutes).
- The line network is prepared in the background after start-up, so the first route search does not wait.

## 0.4.0 - 2026-11-21

- **Route planner card** (`custom:dpmk-route-card`): pick a start and a destination stop and see the next
  connections, with a change if needed (one change, walking up to 250 m between stops). Choose now, depart at
  or arrive by. Shows the times, travel time, lines, the change stop and waiting time, marks the connection
  that arrives first, and shows the live delay of the first vehicle. Slovak and English; the language is a
  card setting. The work is done inside Home Assistant from dpmk.sk data (new websocket commands
  `dpmk/plan_route` and `dpmk/stops`); nothing is sent to other sites.
- **Saved routes**: add "A saved route from one stop to another" (for example home to work) and get a sensor
  `sensor.dpmk_<from>_<to>_next_connection` whose state is when the next connection leaves (with the live delay
  of the first vehicle) and whose attributes hold the next connections, the arrival time, the lines, the number
  of changes and the delay. Refreshed once a minute; start, destination and the number of connections (1-8)
  can be changed in Configure. Good for automations, for example a notice when to leave.
- The line network is read once from the line pages and kept on disk for 12 hours.
- Fix: the dashboard resource of 0.3.2 was rewritten at every start; it is now only written when it changes.

## 0.3.2 - 2026-11-21

- **Cards are always known**: the integration now also adds the card to the dashboard resources (the list
  Home Assistant loads before it draws any card). Before, the card file was added to the page only through
  an extra script URL, and a page opened or hard-refreshed right after a restart, before the integration
  had started, was built without it. That showed "Custom element doesn't exist" or a dashboard that did not
  load, until the next reload. Dashboards defined in YAML cannot be changed this way and keep the old
  behaviour. The resource is removed again when the last stop or place is removed.

## 0.3.1 - 2026-11-09

- **Line filter on both cards**: a switch All / Bus / Tram (Všetky / Autobus / Električka) and one button
  per line; a dropdown ("All lines") when a stop has more than 8 lines. On the departures card it filters the
  list, on the map card it hides the other vehicles. The choice is remembered in the browser and does not
  change the sensor. `show_filter: false` hides it.
- The sensor has a new attribute `line_types` and keeps at least 30 upcoming departures (the cards still
  show the number you set), so a card filtered to one line still has rows to show.

## 0.3.0 - 2026-10-29

- **Database**: the sensor's large attributes that change on every refresh (departures, vehicles, stops,
  lines) are no longer recorded. Before, each sensor added roughly 20-30 MB a day to the Home Assistant
  database, and a big place with many vehicles could pass the 16 KB limit above which attributes are not
  stored at all. The state (the next departure) is still recorded.
- **Timetable reload is safe**: if DPMK fails part-way through the 12-hourly reload, a stop that failed
  keeps its previous timetable (before, the timetable could shrink to a few routes for 12 hours). After a
  failure the load is retried after 5 minutes, then 10, 20 and so on up to an hour, and refreshes during
  that pause make no timetable requests. If DPMK is down at start-up, only the first attempt hits the site.
- **Departures card** redraws only when its sensor, the language or the entity changes, not on every state
  change of every entity in Home Assistant.
- **Cards say "DPMK data is unavailable"** when the sensor is unavailable, instead of "No upcoming
  departures" or "No vehicles within range". The map card also shows its message for a missing entity.
- **Map tiles** are requested without a referrer, so the address of your Home Assistant is not sent to the
  tile server.
- **Faster refreshes**: the schedule is sorted once and each refresh only looks at the departures around
  the current time, instead of expanding every trip of every day type. A refresh is roughly 6-11 times
  faster, which matters for a place with many stops. The result is identical to the old method (checked
  against it on random timetables, both clock changes and public holidays).
- **Timetables are kept on disk**: a restart or a change of options no longer downloads hundreds of pages
  again; the saved copy is used straight away (also when dpmk.sk is down) and renewed in the background
  when it is more than 12 hours old. Changing the line filter reuses it as well. The file is deleted when
  the entry is removed.
- **Timetable reloads run in the background**, so the live data keeps refreshing while they are fetched.
- **Fewer requests at night**: while no vehicle of yours is running or nearby and the next departure is
  20 minutes or more away, the sensor refreshes once a minute at most; it returns to your chosen interval
  as soon as something is due.
- **Easier to read without colour**: a vehicle that is leaving has a dashed outline and one that is
  arriving a solid ring (the legend shows both); departures, vehicles, stops and the map have spoken
  labels for screen readers.
- **Safer cards**: all text from the sensor (stop names, destinations, colours) is escaped before it is
  shown, and the card title is set as plain text.
- Removed an unused function from the DPMK client.
- **Logbook**: the next-departure sensor changes state every time its departure passes, which fills the
  Logbook. To hide it, exclude the sensor (see the README, "Good to know").

## 0.2.2 - 2026-10-29

- The README's pictures and links use full web addresses, so they also show inside HACS in Home Assistant
  (HACS displays the README itself, where a relative path like `docs/images/...` points nowhere). The
  screenshots are in a plain Markdown table.

## 0.2.1 - 2026-10-25

- **Renamed to "Košice Public Transport – DPMK"** (the name Home Assistant and HACS show). The technical
  name `dpmk` is unchanged, so existing installs keep working.
- **Sensor names**: devices are now called `DPMK <stop or place>`, so new sensors get ids like
  `sensor.dpmk_heringes_vysne_opatske_next_departure` or `sensor.dpmk_home_next_departure`. Home Assistant
  never renames an existing entity id by itself: your current sensors keep their ids (and your cards keep
  working), only their device and display names gain the `DPMK` prefix. To get the new id for an existing
  sensor, rename it in its settings (Entity ID), or remove and add the stop again.

- **Every stop now has a position.** The 14 stops that the city's open data lacks (for example Panoráma)
  are placed from OpenStreetMap by `tools/build_stops.py`. Before, a place could never find them.
- Adding a place also offers the stops just **outside** the radius (unticked, with their distance), so a
  stop that is a little too far is one tick away. Only the stops inside the radius are ticked.

## 0.2.0 - 2026-10-25

- **Places**: add several stops near one spot as one place. One sensor, one merged departures list (each
  row says which stop it is from) and one map with all the stops. Stops within a radius are found
  automatically and can be ticked or unticked.
- **The stop list is built in** (`data/stops.json`, 262 stops with positions from the city's open data,
  CC BY 4.0), so adding a stop makes no request to dpmk.sk. When your Home Assistant is in Košice the list
  is sorted by distance. A stop number field covers stops added by DPMK after the list was made.
  `tools/build_stops.py` rebuilds the file.
- **The map centres itself on the stop**; new options: put the map where the stop is, map centre, map
  radius. Existing stops keep the position and radius they had.
- **Default stop or place**: cards without an `entity` use it.
- New option **Language of the cards** (Automatic, Slovak or English); one setting for both cards.
  **Automatic** (follow Home Assistant) is the default. A card's own `language` option still overrides it.
  The time format follows the language.
- The card picker entries are bilingual; the departure line can wrap when a stop name is long.
- Example pictures in the README.

## 0.1.0 - first release

- Choose a DPMK Košice stop by name and add one entry per stop.
- Departures card (`custom:dpmk-departures-card`): line badges in DPMK's colors, destination,
  official time with the real time in brackets, countdown and delay.
- Map card (`custom:dpmk-map-card`): simple gray street map with the buses and trams around the
  stop, green/red ring for arriving/leaving, minutes to the stop.
- Live delays from DPMK's map feed, matched to the exact timetable trip.
- Sensor `sensor.<stop>_next_departure` with the departure and vehicle lists as attributes.
- Options: lines/directions, number of departures, timetable variant, update interval
  (5 to 120 s, default 10 s, the feed is never read more often than every 5 s), vehicles on the
  map (serving this stop or all), stop location and radius.
- Slovak and English; the cards are Slovak by default.
- Integration icon and logo (light and dark) in `brand/` for Home Assistant 2026.3 and newer.
