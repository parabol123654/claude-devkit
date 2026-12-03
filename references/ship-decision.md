# Ship decision template

```markdown
## Ship decision: GO | NO-GO

### Blockers (must fix before ship)
- [persona: finding, file:line]
### Recommended fixes
- [...]
### Acknowledged risks (shipping anyway)
- [risk + mitigation]
### Rollback plan
- Triggers / steps / database / time to rollback
### Specialist reports
- [full reports]
```

Rules: a rollback plan is mandatory before GO; any Critical finding defaults to NO-GO unless the user explicitly accepts the risk.
