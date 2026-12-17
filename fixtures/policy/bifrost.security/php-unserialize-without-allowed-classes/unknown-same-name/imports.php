<?php

namespace App\Http;

use function App\Support\unserialize;
use function unserialize as native_unserialize;

function imported(string $data): mixed
{
    return unserialize($data);
}

function aliased(string $data): mixed
{
    return native_unserialize($data);
}
