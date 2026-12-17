<?php

$host = $_GET['host'];
echo fgets(fsockopen($host, 80));
