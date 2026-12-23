# vim: set filetype=python fileencoding=utf-8:
# -*- coding: utf-8 -*-

#============================================================================#
#                                                                            #
#  Licensed under the Apache License, Version 2.0 (the "License");           #
#  you may not use this file except in compliance with the License.          #
#  You may obtain a copy of the License at                                   #
#                                                                            #
#      http://www.apache.org/licenses/LICENSE-2.0                            #
#                                                                            #
#  Unless required by applicable law or agreed to in writing, software       #
#  distributed under the License is distributed on an "AS IS" BASIS,         #
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.  #
#  See the License for the specific language governing permissions and       #
#  limitations under the License.                                            #
#                                                                            #
#============================================================================#


''' Tests pinning fixup-guard consumption from git-hooks-common. '''


from pathlib import Path as _Path

# PyYAML arrives transitively via the myst-parser docs dependency;
# it is not a declared dev dependency of this project.
import yaml as _yaml

_ROOT = _Path( __file__ ).resolve( ).parents[ 2 ]
_CONFIG = _ROOT / '.auxiliary/configuration/pre-commit.yaml'


def _guard_entry( ) -> tuple[ dict, dict ]:
    ''' Returns the (repo block, hook entry) consuming the guard. '''
    config = _yaml.safe_load( _CONFIG.read_text( ) )
    for block in config[ 'repos' ]:
        if block.get( 'repo' ) == 'https://github.com/emcd/git-hooks-common':
            for entry in block[ 'hooks' ]:
                if entry.get( 'id' ) == 'check-fixup-push':
                    return block, entry
    raise AssertionError( 'git-hooks-common check-fixup-push not wired' )


def test_001_guard_consumed_from_git_hooks_common( ):
    ''' The guard is consumed by pinned rev, not vendored. '''
    block, entry = _guard_entry( )
    assert block[ 'rev' ] == 'v1.0.0'
    assert entry.get( 'fail_fast' ) is True
    assert not ( _ROOT / '.auxiliary/scripts/check-fixup-push.py' ).exists( )
    assert not (
        _ROOT / 'template/.auxiliary/scripts/check-fixup-push.py'
    ).exists( )


def test_002_guard_precedes_other_prepush_hooks( ):
    ''' The guard block is first under repos, before every other hook. '''
    config = _yaml.safe_load( _CONFIG.read_text( ) )
    repos = [ block.get( 'repo' ) for block in config[ 'repos' ] ]
    assert repos[ 0 ] == 'https://github.com/emcd/git-hooks-common'
