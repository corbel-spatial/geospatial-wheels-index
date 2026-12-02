import json
import os
import shutil

import pandas as pd
import semver
from github import Github

SRC_REPO = "cgohlke/geospatial-wheels"


def get_packages() -> dict[str, list]:
    g = Github()
    repo = g.get_repo(SRC_REPO)
    releases = repo.get_releases()

    wheels = []

    for release in releases:
        # tag = release.tag_name
        assets = release.assets
        for asset in assets:
            whl_url = asset.browser_download_url

            binary_name = asset.name[:-4]  # remove ".whl"
            binary_name_elms = binary_name.split("-")
            distribution, version, python_tag, abi_tag, platform = binary_name_elms
            try:
                version = semver.Version.parse(version)
            except ValueError:
                v = version.split(".")
                version = semver.Version(
                    major=int(v[0]),
                    minor=int(v[1]),
                    patch=int(v[2]),
                    prerelease=None,
                    build=v[3],
                )

            wheels.append(
                {
                    "distribution": distribution,
                    "version_major": version.major,
                    "version_minor": version.minor,
                    "version_patch": version.patch,
                    "version_build": version.build,
                    "python_tag": python_tag,
                    "abi_tag": abi_tag,
                    "platform": platform,
                    "whl_url": whl_url,
                }
            )

    assets = pd.DataFrame().from_records(wheels).convert_dtypes()
    # assets.to_csv("assets.csv")
    assets = (
        assets.sort_values(
            by=[
                "version_major",
                "version_minor",
                "version_patch",
                "version_build",
                "python_tag",
                "abi_tag",
                "platform",
            ],
            ascending=False,
        )
        .drop_duplicates(
            subset=[
                "version_major",
                "version_minor",
                "version_patch",
                "version_build",
                "python_tag",
                "abi_tag",
                "platform",
                "distribution",
            ],
            keep="first",
        )
        .reset_index(drop=True)
    )
    assets = assets.to_dict("records")

    package_names = {pkg["distribution"].lower() for pkg in assets}
    package_names = sorted(package_names)

    pkgs = {}
    for package in package_names:
        if package not in pkgs:
            pkgs[package] = []
        for asset in assets:
            if asset["distribution"].lower() == package.lower():
                pkgs[package].append(asset["whl_url"])

    return pkgs


def build_repo(pkgs: dict[str, list], pth="./simple"):
    print("Deleting", pth)
    if os.path.exists(pth):
        shutil.rmtree(pth)

    print("Creating....")
    print(pth)
    os.mkdir(pth)

    with open(os.path.join(pth, "index.txt"), "w") as f:
        print(os.path.join(pth, "index.txt"))
        for name, urls in pkgs.items():
            f.writelines(url + "\n" for url in urls)

    with open(os.path.join(pth, "index.json"), "w") as f:
        print(os.path.join(pth, "index.json"))
        json.dump(pkgs, f, indent=4)

    index_links = []
    for name, pkg in pkgs.items():
        index_links.append(f'<a href="{name}/index.html">{name}</a>')

        os.mkdir(os.path.join(pth, name))
        print(os.path.join(pth, name))

        with open(os.path.join(pth, name, "index.html"), "w") as f:
            print(os.path.join(pth, name, "index.html"))
            f.write(
                f"""
                <!DOCTYPE html>
                    <html>
                      <body>
                        <h1>{name}</h1>
                        <hr>
                """
            )
            f.writelines(f'<a href="{asset}">{asset.split("/")[-1].lower()}</a><br/>' for asset in pkg)

            f.write(
                """
                  <hr>
                  <table width=100% border=0><tr>
                    <td style="text-align:left;"><a href="../index.html")">&larr; Back</a></td>
                    <td style="text-align:right;">Source: <a href="https://github.com/corbel-spatial/geospatial-wheels-index" target="_new">geospatial-wheels-index</a></td>
                  </tr></table>
                  </body>
                </html>
                """
            )

    with open(os.path.join(pth, "index.html"), "w") as f:
        print(os.path.join(pth, "index.html"))
        f.write(
            """
            <!DOCTYPE html>
            <html>
              <body>
            """
        )
        f.write(
            """
                  <h1>Simple Index for <a href="https://github.com/cgohlke/geospatial-wheels" target="_new">cgohlke/geospatial-wheels</a></h1>
                  <hr>
            """
        )
        f.write("<br/>".join(index_links))
        f.write(
            """
                <hr>
                <table width=100% border=0><tr>
                    <td style="text-align:right;">Source: <a href="https://github.com/corbel-spatial/geospatial-wheels-index" target="_new">geospatial-wheels-index</a></td>
                </tr></table>
              </body>
            </html>
            """
        )


if __name__ == "__main__":
    packages = get_packages()
    build_repo(packages)
    print("Done!")
