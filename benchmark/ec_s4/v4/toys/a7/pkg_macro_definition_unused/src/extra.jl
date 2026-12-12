macro twice(ex)
    return :($(esc(ex)) * 2)
end
