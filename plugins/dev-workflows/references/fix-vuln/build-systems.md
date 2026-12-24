# Build Systems - Dependency Detection & Update Patterns

## Detection order

Inspect the repo root (and common subdirectories) for these indicator files in priority order:

| File | Ecosystem |
|---|---|
| `build.gradle` or `build.gradle.kts` | Gradle (Java/Kotlin) |
| `pom.xml` | Maven (Java) |
| `package.json` | Node.js / npm / yarn |
| `requirements.txt`, `Pipfile`, `pyproject.toml` | Python / pip |
| `go.mod` | Go modules |
| `*.csproj` or `*.sln` | .NET / NuGet |
| `Gemfile` | Ruby / Bundler |
| `Cargo.toml` | Rust / Cargo (see its section below) |

Multiple ecosystems may coexist (e.g., a Java backend + npm frontend). Check all of them, and run each command below in the folder of the manifest it concerns. A name, a version or a path goes into a command as `${CLAUDE_PLUGIN_ROOT}/references/install-time-code.md`'s *Names, versions and paths in a command* says: in single quotes, as written here.

---

## Gradle

### Detect library

Search for the artifact ID in all `*.gradle` and `*.gradle.kts` files:

```bash
grep -r 'activemq' . --include='*.gradle' --include='*.gradle.kts' -l
```

Also check `gradle.properties` for version variables:

```bash
grep 'activemq' gradle.properties
```

### Version sources (in priority order)

1. **Version catalog** (`gradle/libs.versions.toml`) - preferred for multi-project builds
2. **`gradle.properties`** - version variables referenced as `${activemqVersion}`
3. **Inline in `build.gradle`** - `implementation "org.apache.activemq:activemq-all:5.16.6"`

### Update

- **Version catalog**: edit `[versions]` section in `gradle/libs.versions.toml`
- **gradle.properties**: update the property value
- **Inline**: update the version string in the dependency declaration
- **A lock follows the edit.** Where a `gradle.lockfile`, or a file under `gradle/dependency-locks/`, holds the library, the build refuses the new version until the lock moves with it: in each project whose lock holds it, `./gradlew ':<project>:dependencies' --update-locks '<group>:<artifact>'`.
- **So does a checksum list.** Where `gradle/verification-metadata.xml` exists, the build refuses an artifact it does not list. `./gradlew --write-verification-metadata <the kinds of checksum it already holds, such as sha256> help` adds the new ones, taken from what was just downloaded, so an entry written that way vouches for nothing: name each one in `notes`, for the user to check against what the publisher states.

The last two are from Gradle's documentation, not measured here.

### Verify build

```bash
./gradlew build -x test    # build without tests first
./gradlew test             # then run tests
```

For a single module: `./gradlew ':<module>:test'`

---

## Maven

Maven commands below are written `./mvnw`, as Gradle's are written `./gradlew`; fall back to `mvn` where the repo ships no wrapper.

### Detect library

```bash
grep -r 'activemq' . --include='pom.xml' -l
```

### Version sources

1. `<dependencyManagement>` section in parent `pom.xml`
2. `<properties>` section: `<activemq.version>5.16.6</activemq.version>`
3. Inline `<version>` in the `<dependency>` block

### Update

Edit the version in the appropriate `pom.xml`. Prefer updating `<properties>` to keep it in one place.

### Verify build

```bash
./mvnw package -DskipTests    # build first
./mvnw test                   # then test
```

---

## npm / yarn / pnpm

**Install without install-time code** (`${CLAUDE_PLUGIN_ROOT}/references/install-time-code.md`): every install in this section, npm's, yarn's and pnpm's alike, skips the scripts a new release ships, and the agent names what it skipped.

### Detect library

```bash
grep '"activemq"' package.json
```

Also check `package-lock.json` or `yarn.lock` for transitive dependencies.

### Distinguish direct vs. transitive

- **Direct** (in `package.json` `dependencies`/`devDependencies`): update `package.json` version constraint and run `npm install --ignore-scripts --allow-git=none` (pnpm, yarn: `install-time-code.md`).
- **Transitive only**: use `overrides` (npm 8.3+) or `resolutions` (yarn) in `package.json`.

### Update direct dependency

```bash
npm install --ignore-scripts --allow-git=none '<package>@<safe-version>'
```

Or edit `package.json` manually and run `npm install --ignore-scripts --allow-git=none`. A workspace member's dependency takes `--workspace '<member>'` as well, and every install that exits `0` the check of its lockfile (`install-time-code.md`).

### Override transitive dependency

```json
// package.json
"overrides": {
  "<package>": "<safe-version>"
}
```

Where `package.json` lists the package itself as well, write `"<package>": "$<package>"`, which takes the version listed there: npm refuses any other text with `EOVERRIDE`.

Then run `npm install --ignore-scripts --allow-git=none` (yarn: `resolutions`, then the install `install-time-code.md` gives).

### Verify

```bash
# `test-baseliner` (verify mode) is what verifies this suite, and it carries
# the watch carve-out. CI=true does NOT reach every watcher — not Karma,
# started directly or through a grunt/gulp task, and not `ng test` — so on
# those scripts the line below never returns, the per-suite bound truncates
# it, and the suite is recorded as a failed run. Run it by hand only where
# `scripts.test` REACHES neither of them -- not directly, and not through
# another npm script or a grunt/gulp task, which is the indirection the
# carve-out follows one level of. Otherwise let `test-baseliner` run the
# suite (dev-workflows:test-baseliner capture step 1 is where the carve-out
# and its replacement commands live).
# On a repository whose root `package.json` carries a `workspaces` field this
# line is the wrong one by hand too, and loudly: measured, it runs the ROOT's
# own `scripts.test` and no workspace's, or exits 1 on
# `npm error Missing script: "test"` where the root declares none. Run one
# `CI=true npm test --if-present --workspace '<name>'` per workspace instead,
# which is the division `test-baseliner` itself issues — where no `Makefile`
# `test` target drives that runner. Where one does, the wrapper rule is asked
# first, the agent folds rather than divides and runs `CI=true make test`, and
# so should you: the recipe is the project's pinned entry point (the same step).
CI=true npm test
```

---

## Python (pip / uv)

**Install without install-time code** (`${CLAUDE_PLUGIN_ROOT}/references/install-time-code.md`): every install below — pip, pipenv and uv — skips the source builds a new release ships, and the agent names what it skipped; Poetry, PDM and Hatch install unchanged (`install-time-code.md`: not yet covered, and why).

### Detect library

```bash
grep -i 'requests' requirements.txt Pipfile pyproject.toml
```

### Update

- **`requirements.txt`**: change `requests==2.28.0` to `requests==<safe-version>` (use `==` for pinned, `>=` for minimum).
- **`Pipfile`**: edit `[packages]` section and run `PIP_ONLY_BINARY=:all: pipenv install`.
- **`pyproject.toml`**: edit `[project.dependencies]` or `[tool.poetry.dependencies]`, then install it — with pip, `pip install --only-binary=:all: -e .`; with uv (a `uv.lock`), `uv lock --no-build` then `uv sync --no-build`, or `uv add --no-build '<package>==<safe-version>'` in one step; with Poetry, PDM or Hatch, by its own command, unchanged (`install-time-code.md`: not yet covered, and why).

### Verify

```bash
'<that python>' -m pip install --only-binary=:all: -r requirements.txt -r '<closing file>'
'<that python>' -m pytest
```

`<that python>` and `<closing file>` are `install-time-code.md`'s: the interpreter that runs the project's tests, and the file that keeps source builds off.

---

## Go modules

### Detect library

```bash
grep 'activemq' go.mod go.sum
```

### Update

```bash
go get '<module>@<safe-version>'
go mod tidy
```

### Verify

```bash
go build ./...
go test ./...
```

---

## .NET / NuGet

### Detect library

```bash
grep -r 'ActiveMQ' . --include='*.csproj' -l
```

### Update

```bash
dotnet add package '<PackageName>' --version '<safe-version>'
```

Or edit `<PackageReference Include="..." Version="...">` in the `.csproj` file.

### Verify

```bash
dotnet build
dotnet test
```

---

## Ruby / Bundler

### Detect library

```bash
grep -i '<gem_name>' Gemfile Gemfile.lock
```

### Version sources

1. `Gemfile` — `gem '<name>', '~> x.y'` or `gem '<name>', '>= x.y.z'`
2. `Gemfile.lock` — pinned resolved version

### Update

Edit the version constraint in `Gemfile`, then:

```bash
bundle update '<gem_name>'
```

Or to update only to the minimum safe version:

```bash
bundle update '<gem_name>' --conservative
```

### Override transitive gem

If the vulnerable gem is a transitive dependency, add an explicit constraint to `Gemfile`:

```ruby
# Gemfile — force safe version of a transitive dependency
gem '<gem_name>', '>= <safe-version>'
```

Then run `bundle update '<gem_name>'`.

### Verify

```bash
bundle exec rspec          # or rake test / bundle exec minitest
```

---

## Rust / Cargo

Cargo runs no dependency code at install time; a crate's `build.rs` runs when it is built, as the build step runs any code.

### Detect library

```bash
grep -n '"<crate>"\|^<crate> =\|^\[dependencies\.<crate>\]\|name = "<crate>"' Cargo.toml Cargo.lock
```

`Cargo.lock` lists every resolved crate, transitive ones included, as a `[[package]]` entry with its `name` and `version`; `Cargo.toml` names only the direct ones.

### Update

```bash
cargo update -p '<crate>@<current-version>' --precise '<safe-version>'
```

`<crate>@<current-version>` names the one entry to move where `Cargo.lock` holds two versions of the crate, which a bare `-p '<crate>'` rejects as ambiguous. That moves the pin in `Cargo.lock`, a transitive crate's included, within what `Cargo.toml` allows; editing `Cargo.toml` alone moves no transitive pin. Where the requirement in `Cargo.toml` excludes the safe version, raise it there first, then run the same command.

### Verify build

```bash
cargo build
cargo test
```

---

## Resolving the dependency tree

A library can be on the classpath or in the bundle without any manifest naming it, because a direct dependency brings it in. Where the ecosystem keeps a lockfile, the lockfile lists every resolved package, transitive ones included, and reading it is enough. Where it keeps none, only the build tool can say, and `vuln-research` runs no command: it returns `NEEDS_TREE`, and `/vuln` Step 2 runs the tree command below and hands the output back to it.

| Ecosystem | Lockfile that lists transitive dependencies | Tree command, where there is none (from the repository's top level) |
|---|---|---|
| Maven | none | `./mvnw -B dependency:tree -DoutputType=text -DoutputFile='<absolute path>' -DappendOutput=true` (the whole reactor, every module's tree appended to that file; never `-q`, which keeps only errors, and the plugin logs the tree at INFO) |
| Gradle | `gradle.lockfile` and `*.lockfile` under `gradle/dependency-locks/`, where dependency locking is on | `./gradlew -q dependencies`, which covers the root project only; in a multi-project build run `./gradlew -q ':<project>:dependencies'` for each project `./gradlew -q projects` lists |
| npm / yarn / pnpm | `package-lock.json`, `npm-shrinkwrap.json`, `yarn.lock`, `pnpm-lock.yaml` | not needed |
| Python | `poetry.lock`, `Pipfile.lock`, `uv.lock`, a fully pinned `requirements*.txt` | not needed where one is on file; otherwise none is run, and the library is searched for in the manifests alone |
| Go | `go.sum`, `go.mod` | not needed |
| .NET / NuGet | `packages.lock.json` | not needed where one is on file; otherwise `dotnet list package --include-transitive` |
| Ruby / Bundler | `Gemfile.lock` | not needed |
| Rust / Cargo | `Cargo.lock` | not needed |

## Transitive dependency strategy

When the vulnerable library is **not** a direct dependency but pulled in transitively:

1. Identify which direct dependency introduces it — from the tree *Resolving the dependency tree* above says how to obtain, which is `vuln-research`'s input and never its command, or from the lockfile.
2. **First choice**: upgrade the direct dependency to a version that already uses the safe transitive version.
3. **Second choice**: force/override the transitive version using the ecosystem mechanism (Gradle `resolutionStrategy`, Maven `dependencyManagement`, npm `overrides`, etc.).
4. Document the override clearly in the commit message.

## Confirming the fix

After the update and the build, read **every** version of the library that is installed now: from the lockfile where the table above names one that lists them, else from the build tool's own tree, and never from a Python environment, which shows what one interpreter holds and not what the project pins. A library can stand at several versions at once: in npm above all, moving the direct dependency leaves an older copy that another package brings in.

```bash
# npm: each copy, under what brings it in (pnpm, yarn: `pnpm why`, `yarn why`)
npm ls --all --package-lock-only '<package>'

# Gradle, for each project
./gradlew -q ':<project>:dependencies' | grep -F -e '<artifact>'

# Maven
./mvnw -B dependency:tree | grep -F -e '<artifact>'

# Go
go list -m all | grep -F -e '<module>'

# Cargo: every version, then what brings one in
grep -A1 -F -e 'name = "<crate>"' Cargo.lock
cargo tree -i '<crate>@<version>'

# Python: the lockfile, or the pin itself
grep -n -i -F -e '<package>' poetry.lock Pipfile.lock uv.lock requirements.txt

# NuGet
dotnet list package --include-transitive | grep -i -F -e '<package>'

# Bundler
grep -n -F -e '<gem_name>' Gemfile.lock
```
