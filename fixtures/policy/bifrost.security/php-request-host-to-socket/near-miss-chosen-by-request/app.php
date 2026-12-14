<?php

function chosenHost(): mixed
{
    if ($_GET['env'] === 'test') {
        return fsockopen('test.status.example', 80);
    }
    return fsockopen('status.example', 80);
}
