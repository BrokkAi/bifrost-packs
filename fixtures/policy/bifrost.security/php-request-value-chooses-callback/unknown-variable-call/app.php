<?php
function variableFunction(): mixed
{
    $name = $_GET['name'];

    return $name();
}
