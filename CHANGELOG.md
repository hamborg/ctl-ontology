# Changelog

All notable changes to CTL are listed here.
Versions follow [semantic versioning](https://semver.org/); before 1.0.0, any release may change existing terms.

## [0.1.0] – 2026-11-30 (first public release)

The first published version. It defines every term used in the study graphs, where the vocabulary was drafted
under the namespace `urn:kgov:control#`. The term names are unchanged; only the namespace is new
(`scripts/migrate_from_urn.py` moves existing data).

### Defined
- Curves: `ctl:Curve`, `ctl:Breakpoint`, `ctl:hasBreakpoint`, `ctl:x`, `ctl:y`, `ctl:interpolation`, `ctl:xUnit`, `ctl:yUnit`, `ctl:xQuantityLabel`, `ctl:yQuantityLabel`.
- Functions: `ctl:CompensationCurve` (a subclass of `s223:Function`), `ctl:usesCurve`, `ctl:instanceOf`, `ctl:role`.
- Binding to devices: `ctl:DeviceRole`, `ctl:actuates`, `ctl:fillsRole`, `ctl:specialises`, `ctl:fillsSlot`, `ctl:selectionCriterion`, `ctl:hasPlacement`.
- Context from the document: `ctl:Intent`, `ctl:intent`, `ctl:OperatingMode`, `ctl:remainsActiveInMode`, `ctl:ApplicabilityScope`, `ctl:appliesTo`, `ctl:withinScope`, `ctl:scopeDescription`, `ctl:activationCondition`, `ctl:priorityStatement`, `ctl:textDescription`, `ctl:sourceLabel`.
- Value sets: `ctl:InterpolationMethod` (`ctl:Linear`, `ctl:Step`) and `ctl:OutputRole` (`ctl:PositionDemand`, `ctl:MinimumPosition`, `ctl:MaximumPosition`).

### Added (not used in the draft)
- `ctl:Step` and `ctl:MaximumPosition`, to complete the two value sets.
