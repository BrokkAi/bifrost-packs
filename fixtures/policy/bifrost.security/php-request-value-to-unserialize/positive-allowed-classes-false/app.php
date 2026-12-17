<?php
function filters(): mixed
{
    // No objects, but the client still chooses every value and type.
    return unserialize($_GET['filters'], ['allowed_classes' => false]);
}

function period(): mixed
{
    return unserialize($_GET['period'], ['allowed_classes' => [DateTimeImmutable::class]]);
}
