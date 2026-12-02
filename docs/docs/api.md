# API Reference — OpenF1 API

The **F1 Dashboard** consumes telemetry, timing, and session data from the free, public [OpenF1 API](https://openf1.org).

- **Base URL:** `https://api.openf1.org/v1/`
- **Authentication:** None required for historical data (2023 onwards)
- **Format:** JSON

---

## Key Endpoints Consumed

### 1. Meetings (`/meetings`)
Provides information on Grand Prix weekends.

- **Parameters:** `year`, `meeting_key`
- **Key Fields:** `meeting_key`, `meeting_name`, `country_name`, `circuit_short_name`, `year`

### 2. Sessions (`/sessions`)
Lists sessions within a race weekend (Practice, Qualifying, Sprint, Race).

- **Parameters:** `meeting_key`, `session_key`
- **Key Fields:** `session_key`, `session_name`, `session_type`, `date_start`, `date_end`

### 3. Drivers (`/drivers`)
Information regarding drivers participating in a session.

- **Parameters:** `session_key`
- **Key Fields:** `driver_number`, `full_name`, `name_acronym`, `team_name`, `team_colour`

### 4. Laps (`/laps`)
Lap times, sectors, speeds, and out-lap flags.

- **Parameters:** `session_key`, `driver_number`
- **Key Fields:** `driver_number`, `lap_number`, `lap_duration`, `duration_sector_1`, `duration_sector_2`, `duration_sector_3`, `is_pit_out_lap`

### 5. Stints (`/stints`)
Tyre stint data: tyre compound, lap start, and lap end.

- **Parameters:** `session_key`, `driver_number`
- **Key Fields:** `driver_number`, `stint_number`, `compound` (`SOFT`, `MEDIUM`, `HARD`, `INTERMEDIATE`, `WET`), `lap_start`, `lap_end`

### 6. Pit Stops (`/pit`)
Pit stop durations and lap numbers.

- **Parameters:** `session_key`
- **Key Fields:** `driver_number`, `lap_number`, `pit_duration`

### 7. Weather (`/weather`)
Meteorological track conditions updated regularly during sessions.

- **Parameters:** `session_key`
- **Key Fields:** `air_temperature`, `track_temperature`, `humidity`, `rainfall`, `wind_speed`
