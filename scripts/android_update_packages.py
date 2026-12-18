"""Plan edition-isolated Android feeds from verified release APKs. No writes here.

72-hour staged publishing: a draft stable release newer than the
published one updates the download card immediately (the netdisk sync
serves the package), but the in-app update feed for tv/mobile waits
until the draft is published -- the feed URL points at GitHub/mirror
copies that do not exist yet, and delaying it also nudges eager users
to the netdisk folders. Lite is small enough to host on the mirror,
so its feed moves with the draft. A draft never replaces or rolls
back a published version: it only counts when strictly newer.
"""
import json
import re

from android_package_names import package_name
from sync_movie_mirror import BASE, LIMIT, REPO, apk_identity, asset


def _candidates(releases, platform):
    published, drafts = [], []
    for release in releases:
        match = re.fullmatch(re.escape(platform) + r'-v(\d+\.\d+\.\d+)(-preview)?', release.get('tag_name', ''))
        if not match:
            continue
        version = match[1]
        preview = bool(release.get('prerelease'))
        if bool(match[2]) != preview:
            raise ValueError('Android release tag/channel mismatch')
        entry = (tuple(map(int, version.split('.'))), not preview, version, release)
        if release.get('draft'):
            # Only stable drafts stage; preview drafts stay invisible.
            if not preview:
                drafts.append(entry)
        elif release.get('published_at'):
            published.append(entry)
    return published, drafts


def plan(output, releases):
    files, versions, cards, cache = {}, {}, {}, {}

    def verified_feed(platform, edition, version, release, stable):
        """Download + verify the APK once per tag; return the feed dict."""
        tag = release['tag_name']
        if tag in cache:
            return cache[tag]
        notes = release.get('body')
        if not isinstance(notes, str) or not notes.strip() or len(notes) > 8000:
            raise ValueError('Android release needs complete notes of at most 8000 characters')
        name = package_name(version, edition)
        body, digest = asset(release, name, output, limit=128 * 1024 * 1024)
        identity = apk_identity(body, lite=True) if edition == 'lite' else apk_identity(body)
        if identity.get('edition') != edition or identity['versionName'] != version:
            raise ValueError('APK edition/version does not match Android release')
        github = f'https://github.com/{REPO}/releases/download/{tag}/{name}'
        hosted = len(body) <= LIMIT
        package = dict(size=len(body), sha256=digest, url=BASE + name if hosted else github)
        feed = dict(schema=1, platform=platform, versionName=version,
            versionCode=identity['versionCode'], minSdk=identity['minSdk'],
            prerelease=not stable, notes=notes, githubUrl=github,
            size=len(body), sha256=digest, url=BASE + name,
            packages={name: package}, release_url=f'https://github.com/{REPO}/releases/tag/{tag}')
        cache[tag] = (feed, body if hosted else None, name, digest)
        return cache[tag]

    for edition in ('mobile', 'tv', 'lite'):
        platform = 'android-' + edition
        published, drafts = _candidates(releases, platform)
        stable_published = [c for c in published if c[1]]
        newest_published = max((c[0] for c in stable_published), default=None)
        # A staged draft counts only when strictly newer than the
        # published stable release; an older draft publishing late
        # (two releases inside one 72h window) must not roll the
        # card or the feed back.
        staged = [c for c in drafts
                  if newest_published is None or c[0] > newest_published]
        staged = max(staged, key=lambda c: c[0]) if staged else None
        if staged is not None:
            # An incomplete draft (assets still uploading, notes not
            # written yet) is not staged yet: warn and keep serving
            # the published version instead of failing every platform.
            release = staged[3]
            names = {a.get('name') for a in release.get('assets', [])
                     if a.get('state') == 'uploaded'}
            name = package_name(staged[2], edition)
            notes = release.get('body')
            if name not in names or name + '.sha256' not in names \
                    or not isinstance(notes, str) or not notes.strip():
                print(f'::warning::staged draft {release["tag_name"]} is '
                      'incomplete; card left on the published version')
                staged = None
        for channel in ('stable', 'preview'):
            eligible = [c for c in published if channel == 'preview' or c[1]]
            feed_entry = max(eligible, key=lambda c: (c[0], c[1])) if eligible else None
            if edition == 'lite' and staged is not None and (
                    feed_entry is None or staged[0] >= feed_entry[0]):
                feed_entry = staged
            if feed_entry is None and not (channel == 'stable' and staged is not None):
                continue
            if feed_entry is not None:
                _, stable, version, release = feed_entry
                feed, hosted_body, name, digest = verified_feed(
                    platform, edition, version, release, stable)
                if hosted_body is not None:
                    files[name] = hosted_body
                    files[name + '.sha256'] = (digest + '  ' + name + '\n').encode('ascii')
                path = 'updates/' + platform + ('-preview' if channel == 'preview' else '') + '.json'
                previous_path = output / path
                if previous_path.exists():
                    previous = json.loads(previous_path.read_text(encoding='utf-8'))
                    if previous['versionCode'] > feed['versionCode']:
                        # A stable-only page of releases must not erase a newer saved preview.
                        if channel == 'preview':
                            continue
                        raise ValueError('Refusing Android platform rollback')
                    if previous['versionCode'] == feed['versionCode'] and any(
                            previous.get(key) != feed.get(key) for key in ('versionName', 'sha256', 'size', 'platform')):
                        raise ValueError('Refusing to replace an Android version')
                files[path] = (json.dumps(feed, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
                if channel == 'stable':
                    versions[platform] = version
                    cards[platform] = dict(size=feed['size'], sha256=feed['sha256'], url=feed['packages'][package_name(version, edition)]['url'])
            if channel == 'stable' and staged is not None and edition != 'lite':
                # Card first, feed later: verify the staged APK (via
                # the asset API) for size/sha256/identity, but write
                # neither the feed nor a mirrored copy yet.
                _, _, version, release = staged
                feed, _, name, _ = verified_feed(platform, edition, version, release, True)
                previous_path = output / ('updates/' + platform + '.json')
                if previous_path.exists():
                    previous = json.loads(previous_path.read_text(encoding='utf-8'))
                    if previous['versionCode'] > feed['versionCode']:
                        raise ValueError('Refusing Android platform rollback')
                versions[platform] = version
                cards[platform] = dict(size=feed['size'], sha256=feed['sha256'],
                                       url=feed['githubUrl'])
    return files, versions, cards
