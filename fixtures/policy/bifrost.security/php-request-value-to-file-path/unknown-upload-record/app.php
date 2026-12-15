<?php

function recordTemporaryFile(): void
{
    $upload = $_FILES['doc'];
    copy($upload['tmp_name'], '/srv/uploads/current.pdf');
}
