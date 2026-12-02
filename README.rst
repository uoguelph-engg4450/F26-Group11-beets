beets: ENGG*4450 Group 11 (Fall 2026)
=====================================

This repository is Group 11's copy of `beets <https://github.com/beetbox/beets>`_
2.14.1, the command-line music library manager, extended for ENGG*4450 Large
Scale Software Architecture Engineering. The ``main`` branch contains the final
integrated version with all of our changes.

- **GitHub repository:** https://github.com/uoguelph-engg4450/F26-Group11-beets
- **Jira project:** https://engg4450f26team11.atlassian.net/jira/software/projects/KAN/summary

What we changed
---------------

+-------------------+--------+--------------------------------------------------+
| Work item         | Sprint | Change                                           |
+===================+========+==================================================+
| Bug #7113         | 2      | ``replaygain``: ``threads: 0`` in the            |
|                   |        | configuration no longer crashes                  |
|                   |        | ``beet replaygain``; it disables parallelism,    |
|                   |        | like ``--threads 0``.                            |
+-------------------+--------+--------------------------------------------------+
| Bug #6963         | 2      | ``replaygain``: tracks and albums whose files    |
|                   |        | are missing from disk are skipped with a warning |
|                   |        | suggesting ``beet update``, instead of failing   |
|                   |        | and hanging.                                     |
+-------------------+--------+--------------------------------------------------+
| Feature #1594     | 4      | Relative paths in a configuration file passed    |
|                   |        | with ``-c``/``--config`` are resolved from the   |
|                   |        | folder containing that file. ``beet -v`` shows   |
|                   |        | the folder each configuration source resolves    |
|                   |        | relative paths from.                             |
+-------------------+--------+--------------------------------------------------+

Sprints 1 and 3 produced the architecture analysis and the requirements and
design for feature #1594; their reports are submitted separately.

Main files changed for feature #1594:

- ``beets/ui/__init__.py``: the ``-c`` file is loaded with
  ``set_file(..., base_for_paths=True)``.
- ``beets/__init__.py``: ``IncludeLazyConfig.relative_path_base()`` and the
  updated ``log_sources()`` for ``beet -v`` output.
- ``docs/reference/config.rst``, ``docs/reference/cli.rst`` and
  ``docs/changelog.rst``: documentation and migration note.
- Tests: ``test/ui/test_ui.py`` (``ConfigTest``),
  ``test/ui/test_cli_config_relative_paths.py`` and
  ``test/test_include_lazy_config.py``.

Requirements
------------

- Python **3.10 to 3.14**. Python 3.15 is not supported yet.
- Git.
- Optional, only for trying the ``replaygain`` fixes: a ReplayGain backend such
  as `ffmpeg <https://ffmpeg.org/download.html>`_ on your ``PATH``.

Setup
-----

Clone the repository and create a virtual environment inside it.

Windows (PowerShell):

::

    git clone https://github.com/uoguelph-engg4450/F26-Group11-beets.git
    cd F26-Group11-beets
    python -m venv .venv
    .venv\Scripts\activate
    python -m pip install --upgrade pip
    pip install -e . --group test

If PowerShell says running scripts is disabled, run
``Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`` once and activate
again.

macOS / Linux:

::

    git clone https://github.com/uoguelph-engg4450/F26-Group11-beets.git
    cd F26-Group11-beets
    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    pip install -e . --group test

``-e`` installs beets from this folder, so code changes take effect without
reinstalling. ``--group test`` installs the test dependencies and needs pip 25.1
or newer, which is why pip is upgraded first.

Check the installation:

::

    beet version

Running beets
-------------

Activate the virtual environment in each new terminal before using ``beet``.
Basic commands:

::

    beet import -A <folder or file>   # add music without online tagging
    beet ls                           # list the library
    beet -v ls                        # same, with debug output

Trying feature #1594 (portable configuration)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Windows (PowerShell), from the repository folder:

::

    mkdir C:\temp\vinyl\Music
    Set-Content C:\temp\vinyl\config.yaml "library: vinyl.db`ndirectory: Music"
    beet -v -c C:\temp\vinyl\config.yaml ls 2>&1 | Select-String "library database|relative paths"
    beet -c C:\temp\vinyl\config.yaml import -A test\rsrc\full.mp3
    mkdir C:\temp\moved
    Move-Item C:\temp\vinyl C:\temp\moved\vinyl
    beet -c C:\temp\moved\vinyl\config.yaml ls

The database and music folder are created in ``C:\temp\vinyl``, next to the
configuration file. After the whole folder is moved, the imported track is still
listed.

macOS / Linux:

::

    mkdir -p ~/temp/vinyl/Music
    printf 'library: vinyl.db\ndirectory: Music\n' > ~/temp/vinyl/config.yaml
    beet -v -c ~/temp/vinyl/config.yaml ls 2>&1 | grep -E "library database|relative paths"
    beet -c ~/temp/vinyl/config.yaml import -A test/rsrc/full.mp3
    mkdir -p ~/temp/moved
    mv ~/temp/vinyl ~/temp/moved/vinyl
    beet -c ~/temp/moved/vinyl/config.yaml ls

Trying the replaygain fixes (#7113, #6963)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Requires ffmpeg. Using the collection from the previous example:

::

    Add-Content C:\temp\moved\vinyl\config.yaml "plugins: replaygain`nreplaygain:`n  backend: ffmpeg`n  threads: 0"
    beet -c C:\temp\moved\vinyl\config.yaml replaygain

``threads: 0`` now runs without crashing (#7113). To check #6963, delete the
imported file from ``C:\temp\moved\vinyl\Music`` and run ``beet replaygain``
again: beets prints a warning suggesting ``beet update`` and continues instead
of failing.

Running the tests
-----------------

With the virtual environment active, from the repository folder:

Tests for feature #1594:

::

    pytest test/ui/test_ui.py test/ui/test_cli_config_relative_paths.py test/test_include_lazy_config.py

White-box coverage of ``IncludeLazyConfig`` (the ``beets/__init__.py`` row
should show 100% statements and branches):

::

    pytest test/test_include_lazy_config.py --cov=beets --cov-branch --cov-report=term-missing

ReplayGain plugin tests (tests needing a backend that is not installed are
skipped):

::

    pytest test/plugins/test_replaygain.py

Full test suite (several minutes):

::

    pytest

Lint and formatting checks:

::

    pip install ruff
    ruff check beets test
    ruff format --check beets test

Continuous integration (``.github/workflows/ci.yaml``) runs the full suite on
Ubuntu and Windows with Python 3.10 to 3.14 for every pull request.

Team
----

Hadi Ammar, Noah Peart, Ahmad Alwan, Omar Alomari, Mustafa Abdelmegid, Matthew
Yu, Jamie Lanot, Aiden Waterman.

An LLM was used to help analyse the code and assisted in issues that arose during 
implementation, tests and documentation. All changes were reviewed, run and
tested by the team.

----

.. image:: https://img.shields.io/pypi/v/beets.svg
    :target: https://pypi.python.org/pypi/beets

.. image:: https://img.shields.io/codecov/c/github/beetbox/beets.svg
    :target: https://app.codecov.io/github/beetbox/beets

.. image:: https://img.shields.io/github/actions/workflow/status/beetbox/beets/ci.yaml
    :target: https://github.com/beetbox/beets/actions

.. image:: https://repology.org/badge/tiny-repos/beets.svg
    :target: https://repology.org/project/beets/versions

beets
=====

Beets is the media library management system for obsessive music geeks.

The purpose of beets is to get your music collection right once and for all. It
catalogs your collection, automatically improving its metadata as it goes. It
then provides a suite of tools for manipulating and accessing your music.

Here's an example of beets' brainy tag corrector doing its thing:

::

    $ beet import ~/music/ladytron
    Tagging:
        Ladytron - Witching Hour
    (Similarity: 98.4%)
     * Last One Standing      -> The Last One Standing
     * Beauty                 -> Beauty*2
     * White Light Generation -> Whitelightgenerator
     * All the Way            -> All the Way...

Because beets is designed as a library, it can do almost anything you can
imagine for your music collection. Via plugins_, beets becomes a panacea:

- Fetch or calculate all the metadata you could possibly need: `album art`_,
  lyrics_, genres_, tempos_, ReplayGain_ levels, or `acoustic fingerprints`_.
- Get metadata from MusicBrainz_, Discogs_, and Beatport_. Or guess metadata
  using songs' filenames or their acoustic fingerprints.
- `Transcode audio`_ to any format you like.
- Check your library for `duplicate tracks and albums`_ or for `albums that are
  missing tracks`_.
- Clean up crufty tags left behind by other, less-awesome tools.
- Embed and extract album art from files' metadata.
- Browse your music library graphically through a Web browser and play it in any
  browser that supports `HTML5 Audio`_.
- Analyze music files' metadata from the command line.
- Listen to your library with a music player that speaks the MPD_ protocol and
  works with a staggering variety of interfaces.

If beets doesn't do what you want yet, `writing your own plugin`_ is shockingly
simple if you know a little Python.

.. _acoustic fingerprints: https://beets.readthedocs.org/page/plugins/chroma.html

.. _album art: https://beets.readthedocs.org/page/plugins/fetchart.html

.. _albums that are missing tracks: https://beets.readthedocs.org/page/plugins/missing.html

.. _beatport: https://www.beatport.com

.. _discogs: https://www.discogs.com/

.. _duplicate tracks and albums: https://beets.readthedocs.org/page/plugins/duplicates.html

.. _genres: https://beets.readthedocs.org/page/plugins/lastgenre.html

.. _html5 audio: https://html.spec.whatwg.org/multipage/media.html#the-audio-element

.. _lyrics: https://beets.readthedocs.org/page/plugins/lyrics.html

.. _mpd: https://www.musicpd.org/

.. _musicbrainz: https://musicbrainz.org/

.. _musicbrainz music collection: https://musicbrainz.org/doc/Collections/

.. _plugins: https://beets.readthedocs.org/page/plugins/

.. _replaygain: https://beets.readthedocs.org/page/plugins/replaygain.html

.. _tempos: https://beets.readthedocs.org/page/plugins/acousticbrainz.html

.. _transcode audio: https://beets.readthedocs.org/page/plugins/convert.html

.. _writing your own plugin: https://beets.readthedocs.org/page/dev/plugins/index.html

Install
-------

You can install beets by typing ``pip install beets`` or directly from Github
(see details here_). Beets has also been packaged in the `software
repositories`_ of several distributions. Check out the `Getting Started`_ guide
for more information.

.. _getting started: https://beets.readthedocs.org/page/guides/main.html

.. _here: https://beets.readthedocs.io/en/latest/faq.html#run-the-latest-source-version-of-beets

.. _software repositories: https://repology.org/project/beets/versions

Contribute
----------

Thank you for considering contributing to ``beets``! Whether you're a programmer
or not, you should be able to find all the info you need at CONTRIBUTING.rst_.

.. _contributing.rst: https://github.com/beetbox/beets/blob/master/CONTRIBUTING.rst

Read More
---------

Learn more about beets at `its Web site`_. Follow `@b33ts`_ on Mastodon for news
and updates.

.. _@b33ts: https://fosstodon.org/@beets

.. _its web site: https://beets.io/

Contact
-------

- Encountered a bug you'd like to report? Check out our `issue tracker`_!

  - If your issue hasn't already been reported, please `open a new ticket`_ and
    we'll be in touch with you shortly.
  - If you'd like to vote on a feature/bug, simply give a :+1: on issues you'd
    like to see prioritized over others.
  - Need help/support, would like to start a discussion, have an idea for a new
    feature, or would just like to introduce yourself to the team? Check out
    `GitHub Discussions`_!

.. _github discussions: https://github.com/beetbox/beets/discussions

.. _issue tracker: https://github.com/beetbox/beets/issues

.. _open a new ticket: https://github.com/beetbox/beets/issues/new/choose

Authors
-------

Beets is by `Adrian Sampson`_ with a supporting cast of thousands.

.. _adrian sampson: https://www.cs.cornell.edu/~asampson/
