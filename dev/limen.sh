# What mac_app.sh and linux_app.sh have in common; they read it from the
# repository's folder. Sets limen, version and grants.
limen=${LIMEN:-limen}
# the branch at the sidebar's foot takes what came with this one
need=0.9.30
have=$("$limen" --version | sed 's/^limen //')
if [ "$(printf '%s\n%s\n' "$need" "$have" | sort -V | head -1)" != "$need" ]; then
  echo "Limen Code needs Limen $need or later, and this is $have: brew update && brew upgrade limen" >&2
  exit 1
fi
version=$(sed -n 's/^version = "\(.*\)"/\1/p' limen.toml)

# All the window may ever do: show itself, read and write the folder picked in
# the system's dialog, and use the clipboard. That is built into it.
grants="--grant ui=window --grant ui=files --grant ui=recent --grant ui=clipboard"
