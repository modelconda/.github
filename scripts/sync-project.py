#!/usr/bin/env python3
"""Add every open modelconda issue and pull request to the org project board.

Usage: python scripts/sync-project.py [--dry-run]

Items already on the board are left alone. New issues start as Todo and new pull requests as In
progress, and open items without a status get the same. Needs `gh` with a token that can read the
repositories' issues and pull requests and write organization projects.
"""

import argparse
import json
import os
import subprocess
import sys

ORG = os.environ.get("PROJECT_OWNER", "modelconda")
NUMBER = int(os.environ.get("PROJECT_NUMBER", "2"))
START = {"Issue": "Todo", "PullRequest": "In progress"}

PROJECT = """query($org: String!, $number: Int!, $after: String) {
  organization(login: $org) {
    projectV2(number: $number) {
      id
      field(name: "Status") { ... on ProjectV2SingleSelectField { id options { id name } } }
      items(first: 100, after: $after) {
        pageInfo { hasNextPage endCursor }
        nodes {
          id
          content { ... on Issue { id } ... on PullRequest { id } }
          fieldValueByName(name: "Status") { ... on ProjectV2ItemFieldSingleSelectValue { name } }
        }
      }
    }
  }
}"""
SEARCH = """query($query: String!, $after: String) {
  search(query: $query, type: ISSUE, first: 100, after: $after) {
    pageInfo { hasNextPage endCursor }
    nodes {
      __typename
      ... on Issue { id number repository { name } }
      ... on PullRequest { id number repository { name } }
    }
  }
}"""
ADD = """mutation($project: ID!, $content: ID!) {
  addProjectV2ItemById(input: {projectId: $project, contentId: $content}) { item { id } }
}"""
SET_STATUS = """mutation($project: ID!, $item: ID!, $field: ID!, $option: String!) {
  updateProjectV2ItemFieldValue(input: {
    projectId: $project, itemId: $item, fieldId: $field, value: {singleSelectOptionId: $option}
  }) { projectV2Item { id } }
}"""


def graphql(document, **variables):
    result = subprocess.run(
        ["gh", "api", "graphql", "--input", "-"],
        input=json.dumps({"query": document, "variables": variables}),
        capture_output=True,
        text=True,
    )
    data = json.loads(result.stdout) if result.stdout.strip().startswith("{") else {}
    if result.returncode or data.get("errors"):
        sys.exit(f"GraphQL request failed: {data.get('errors') or result.stderr.strip()}")
    return data["data"]


def board():
    after, items, project = None, {}, None
    while True:
        project = graphql(PROJECT, org=ORG, number=NUMBER, after=after)["organization"]["projectV2"]
        for node in project["items"]["nodes"]:
            if node["content"]:
                items[node["content"]["id"]] = (node["id"], (node["fieldValueByName"] or {}).get("name"))
        page = project["items"]["pageInfo"]
        if not page["hasNextPage"]:
            return project, items
        after = page["endCursor"]


def open_items():
    after, found = None, []
    while True:
        search = graphql(SEARCH, query=f"org:{ORG} is:open", after=after)["search"]
        found += [node for node in search["nodes"] if node]
        if not search["pageInfo"]["hasNextPage"]:
            return found
        after = search["pageInfo"]["endCursor"]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="list the changes without making them")
    args = parser.parse_args()

    project, items = board()
    options = {option["name"]: option["id"] for option in project["field"]["options"]}
    added = updated = 0
    for node in open_items():
        label = f"{node['repository']['name']}#{node['number']}"
        status = START[node["__typename"]]
        item, current = items.get(node["id"], (None, None))
        if item and current:
            continue
        print(f"{'add' if not item else 'set status of'} {label} as {status}")
        if args.dry_run:
            continue
        if not item:
            item = graphql(ADD, project=project["id"], content=node["id"])["addProjectV2ItemById"]["item"]["id"]
            added += 1
        else:
            updated += 1
        graphql(SET_STATUS, project=project["id"], item=item, field=project["field"]["id"], option=options[status])
    print(f"Added {added} items and set the status of {updated} more on project {NUMBER}.")


if __name__ == "__main__":
    main()
