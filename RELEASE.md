# Releases

1. Make a git tag: `git tag vX.Y.Z` where `X.Y.Z` is the version tag
2. Update `CHANGELOG.md`
3. Push to `development`: `git push origin development`
4. Rebase `development` upon `master`: `git checkout master && git pull origin development --rebase`
5. Push to `master`: `git push origin master`
6. Push tags: `git push origin --tags`
