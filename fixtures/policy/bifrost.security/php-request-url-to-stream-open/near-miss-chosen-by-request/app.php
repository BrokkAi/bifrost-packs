<?php

function chosenFeed(): string|false
{
    if ($_GET['feed'] === 'jobs') {
        return file_get_contents('https://feeds.example/jobs.xml');
    }
    return file_get_contents('https://feeds.example/news.xml');
}
