# Staged host additions

Blood 0.0.26 has no public calls for some desktop services. Each `NN-name.py` here adds one of them to a disposable copy of the SDK. `scripts/blood-env` runs them in order with the stage's `pkg/ui` directory as the only argument. The real SDK is never changed.

- Insert at a marker that occurs exactly once, and exit with an error otherwise.
- Keep the added C in a separate `.inc` file and insert as little as possible.
- Export functions named `blood_linux_*`. The package declares them weak, so it still links against a stock host.
- Delete an addition as soon as a Blood release provides the service.
