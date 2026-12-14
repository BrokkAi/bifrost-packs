<?php
function compressed(): mixed
{
    return unserialize(gzuncompress($_COOKIE['state']));
}
