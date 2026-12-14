<?php

namespace App\Jobs;

use function unserialize;

$job = unserialize(stream_get_contents(STDIN));
$job->run();
